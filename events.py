"""Estados de fadiga e eventos enviados à API.

- compute_fatigue_state: tempo de olhos fechados -> estado 0 a 3 do painel do ESP32.
- EpisodeTracker e DurationTracker: agrupam frames em episódios de fadiga e de bocejo.
- EventStore: fila local em SQLite (config.EDGE_DB, tabela Local_EventoFadiga).
- EventSender: thread que envia os eventos para POST /api/v1/eventos e reenvia os
  pendentes quando a API volta (a inferência nunca espera a rede).
Testes: python test_events.py.
"""
import json
import queue
import sqlite3
import threading

import requests

import config

NIVEL = {"1": "baixo", "2": "medio", "3": "alto"}


def compute_fatigue_state(is_closed, timer):
    """Mapeia o tempo contínuo de olhos fechados (s) para os 4 estados do painel do ESP32 (RN01, RN02)."""
    if not is_closed or timer < config.BLINK_IGNORE_TIME:
        return "0"  # Atento
    if timer < config.ATTENTION_TIME:
        return "1"  # Fadiga leve
    if timer < config.ALERT_TIME:
        return "2"  # Fadiga grave
    return "3"  # Dormindo


class EpisodeTracker:
    """Agrupa frames de olhos fechados em episódios; ao reabrir, devolve 1 evento se chegou ao estado >= 1."""

    def __init__(self):
        self.start, self.max_state, self.max_conf = None, "0", 0.0

    def update(self, is_closed, state, now, conf):
        if is_closed:
            if self.start is None:
                self.start = now
            self.max_state = max(self.max_state, state)
            self.max_conf = max(self.max_conf, conf)
            return None
        ev = None
        if self.start is not None and self.max_state != "0":
            ev = {"inicio": self.start, "duracao_ms": round((now - self.start) * 1000), "nivel": NIVEL[self.max_state],
                  "confianca": self.max_conf, "alerta": self.max_state == "3"}
        self.start, self.max_state, self.max_conf = None, "0", 0.0
        return ev


class DurationTracker:
    """Episódio contínuo de um sinal (ex.: bocejo); ao terminar, devolve 1 evento se durou ao menos `min_s`."""

    def __init__(self, min_s):
        self.min_s, self.start, self.max_conf = min_s, None, 0.0

    def update(self, active, now, conf):
        if active:
            if self.start is None:
                self.start = now
            self.max_conf = max(self.max_conf, conf)
            return None
        ev = None
        if self.start is not None and now - self.start >= self.min_s:
            ev = {"inicio": self.start, "duracao_ms": round((now - self.start) * 1000), "nivel": "baixo",
                  "confianca": self.max_conf, "alerta": False}
        self.start, self.max_conf = None, 0.0
        return ev


class EventStore:
    """Fila persistente em SQLite: o evento é gravado antes de ser enviado, então nada se perde offline (RN06/RN09).

    Tabela Local_EventoFadiga do TCI (seção 3.7). `id_viagem` fica NULL: quem resolve a viagem ativa é a API (RN05).
    `payload` é coluna extra: guarda o JSON completo (nível, alerta, telemetria) para o reenvio ser idêntico."""

    def __init__(self, path):
        self.con = sqlite3.connect(path)
        self.con.execute("CREATE TABLE IF NOT EXISTS Local_EventoFadiga ("
                         "id_evento_local INTEGER PRIMARY KEY AUTOINCREMENT, id_viagem INTEGER, data_hora TEXT NOT NULL,"
                         " tipo_evento TEXT NOT NULL, duracao_ms REAL, confianca REAL,"
                         " sincronizado INTEGER NOT NULL DEFAULT 0, payload TEXT NOT NULL)")
        # edge.db antigo (fila eventos_locais): migra o que ainda não foi enviado.
        if self.con.execute("SELECT 1 FROM sqlite_master WHERE name = 'eventos_locais'").fetchone():
            for (payload,) in self.con.execute("SELECT payload FROM eventos_locais WHERE enviado = 0 ORDER BY id").fetchall():
                self.add(json.loads(payload))
            self.con.execute("UPDATE eventos_locais SET enviado = 1")
        self.con.commit()

    def add(self, payload):
        tipo = payload.get("evento_tipo", "").removeprefix("FADIGA_").lower()  # FADIGA_OLHOS_FECHADOS -> olhos_fechados
        self.con.execute("INSERT INTO Local_EventoFadiga (data_hora, tipo_evento, duracao_ms, confianca, payload)"
                         " VALUES (?, ?, ?, ?, ?)", (payload.get("timestamp", ""), tipo, payload.get("duracao_ms"),
                                                     payload.get("confiabilidade_modelo"), json.dumps(payload)))
        self.con.commit()

    def pendentes(self):
        return self.con.execute("SELECT COUNT(*) FROM Local_EventoFadiga WHERE sincronizado = 0").fetchone()[0]

    def rejeitados(self):
        return self.con.execute("SELECT COUNT(*) FROM Local_EventoFadiga WHERE sincronizado = 2").fetchone()[0]

    def flush(self, post):
        """Envia em ordem; para no primeiro erro de rede/servidor. Devolve quantos foram enviados.

        Erro 4xx (ex.: 404 dispositivo, 409 sem viagem) não melhora com nova tentativa: o evento fica guardado com
        sincronizado = 2 (rejeitado) e a fila segue, para um evento ruim não travar os seguintes."""
        enviados = 0
        for id_, payload in self.con.execute("SELECT id_evento_local, payload FROM Local_EventoFadiga"
                                             " WHERE sincronizado = 0 ORDER BY id_evento_local").fetchall():
            try:
                post(json.loads(payload))
                status = 1
            except Exception as e:
                codigo = getattr(getattr(e, "response", None), "status_code", None)
                if codigo is None or not 400 <= codigo < 500 or codigo in (408, 429):
                    break  # rede fora, 5xx, timeout ou excesso de requisições: tenta de novo depois
                print(f"[events] API recusou o evento local {id_} (HTTP {codigo}): {e.response.text[:200]}")
                status = 2
            self.con.execute("UPDATE Local_EventoFadiga SET sincronizado = ? WHERE id_evento_local = ?", (status, id_))
            self.con.commit()
            enviados += status == 1
        return enviados


class EventSender:
    """Envia eventos numa thread própria, para a API nunca bloquear a inferência (RN07)."""

    def __init__(self, url=None, db_path=None):
        self.url = (url if url is not None else config.API_URL).rstrip("/")
        self.db_path = db_path or config.EDGE_DB
        self.q = queue.Queue()
        if self.url:
            threading.Thread(target=self._run, daemon=True).start()
        else:
            print("[events] config.API_URL vazio: envio de eventos desativado.")

    def send(self, payload):
        if self.url:
            self.q.put(payload)

    def _post(self, payload):
        requests.post(f"{self.url}/api/v1/eventos", json=payload, timeout=2).raise_for_status()

    def _run(self):
        store, offline = EventStore(self.db_path), False
        while True:
            try:
                store.add(self.q.get(timeout=5))
            except queue.Empty:
                pass
            store.flush(self._post)
            pend = store.pendentes()
            if pend and not offline:
                print(f"[events] API indisponível: {pend} evento(s) guardado(s) em {self.db_path}, novo envio a cada 5 s.")
            offline = bool(pend)
