"""Rodar na raiz do projeto: python test_events.py"""
import json
import os
import sqlite3
import tempfile

import config
from events import DurationTracker, EpisodeTracker, EventStore, compute_fatigue_state


def episodio(frames):
    t, out = EpisodeTracker(), []
    for now, closed, state, conf in frames:
        ev = t.update(closed, state, now, conf)
        if ev:
            out.append(ev)
    return out


# piscada (estado 0) não gera evento
assert episodio([(0, True, "0", 0.9), (0.2, True, "0", 0.9), (0.25, False, "0", 0)]) == []
# fadiga leve que termina em 1,0 s: 1 evento "baixo"
ev = episodio([(10, True, "1", 0.8), (10.5, True, "1", 0.9), (11, False, "0", 0)])
assert ev == [{"inicio": 10, "duracao_ms": 1000, "nivel": "baixo", "confianca": 0.9, "alerta": False}]
# chegou ao estado 3: nível alto e alerta emitido; depois novo episódio independente
ev = episodio([(0, True, "1", 0.7), (2, True, "2", 0.7), (5, True, "3", 0.95), (6, False, "0", 0),
               (20, True, "2", 0.6), (22, False, "0", 0)])
assert [(e["nivel"], e["alerta"], e["duracao_ms"]) for e in ev] == [("alto", True, 6000), ("medio", False, 2000)]

# armazenamento offline: falha preserva e mantém a ordem; reenvio entrega tudo uma vez só
store = EventStore(os.path.join(tempfile.mkdtemp(), "edge.db"))
for i in (1, 2, 3):
    store.add({"n": i})
enviados = []


def api_fora(_):
    raise ConnectionError


assert store.flush(api_fora) == 0 and store.pendentes() == 3
assert store.flush(enviados.append) == 3 and enviados == [{"n": 1}, {"n": 2}, {"n": 3}]
assert store.pendentes() == 0 and store.flush(enviados.append) == 0

# falha no meio: o que já foi enviado não repete
store.add({"n": 4}); store.add({"n": 5})
tentativas = []


def falha_no_segundo(p):
    tentativas.append(p["n"])
    if p["n"] == 5:
        raise ConnectionError


assert store.flush(falha_no_segundo) == 1 and store.pendentes() == 1

# bocejo: só vira evento se durar >= min_s; sinal intermitente curto não gera nada
d = DurationTracker(1.0)
assert [d.update(a, t, c) for t, a, c in ((0, True, 0.7), (0.4, True, 0.9), (0.8, False, 0))] == [None, None, None]
assert d.update(True, 10, 0.8) is None and d.update(True, 11.5, 0.95) is None
ev = d.update(False, 12, 0)
assert ev == {"inicio": 10, "duracao_ms": 2000, "nivel": "baixo", "confianca": 0.95, "alerta": False}
assert d.update(False, 13, 0) is None  # nada pendente depois do evento
# Local_EventoFadiga (TCI): colunas preenchidas e evento sobrevive a reinício do app com a API fora (Tabela 5)
caminho = os.path.join(tempfile.mkdtemp(), "edge.db")
ev = {"timestamp": "2026-10-08T12:00:00+00:00", "evento_tipo": "FADIGA_OLHOS_FECHADOS", "duracao_ms": 1850,
      "confiabilidade_modelo": 0.94}
s1 = EventStore(caminho)
s1.add(ev)
assert s1.flush(api_fora) == 0
s1.con.close()  # "queda": processo encerrado com o evento pendente
s2 = EventStore(caminho)
assert s2.con.execute("SELECT data_hora, tipo_evento, duracao_ms, confianca, sincronizado, id_viagem FROM Local_EventoFadiga"
                      ).fetchall() == [("2026-10-08T12:00:00+00:00", "olhos_fechados", 1850, 0.94, 0, None)]
recebidos = []
assert s2.flush(recebidos.append) == 1 and recebidos == [ev] and s2.pendentes() == 0

# edge.db antigo (eventos_locais): pendentes migram uma vez só
caminho = os.path.join(tempfile.mkdtemp(), "edge.db")
antigo = sqlite3.connect(caminho)
antigo.execute("CREATE TABLE eventos_locais (id INTEGER PRIMARY KEY AUTOINCREMENT, payload TEXT NOT NULL, enviado INTEGER NOT NULL DEFAULT 0)")
antigo.executemany("INSERT INTO eventos_locais (payload, enviado) VALUES (?, ?)", [(json.dumps({"n": 1}), 1), (json.dumps(ev), 0)])
antigo.commit(); antigo.close()
assert EventStore(caminho).pendentes() == 1 and EventStore(caminho).pendentes() == 1
# regra de estados do painel (CT01-CT04, CT13; RN01/RN02), com os limiares do config.py
B, A, F = config.BLINK_IGNORE_TIME, config.ATTENTION_TIME, config.ALERT_TIME
assert compute_fatigue_state(False, 0) == "0"                       # CT01 atento
assert compute_fatigue_state(True, B - 0.01) == "0"                  # CT02/CT13 piscada não é fadiga
assert [compute_fatigue_state(True, t) for t in (B, A - 0.01, A, F - 0.01, F, F + 10)] == ["1", "1", "2", "2", "3", "3"]  # CT03
assert compute_fatigue_state(False, F + 10) == "0"                   # CT04 olhos abertos encerram o alerta

# fila: erro 4xx (sem viagem/dispositivo) é guardado como rejeitado e não trava os eventos seguintes
class Resposta:
    def __init__(self, status_code):
        self.status_code, self.text = status_code, "detalhe"


class ErroHTTP(Exception):
    def __init__(self, status_code):
        super().__init__(f"HTTP {status_code}")
        self.response = Resposta(status_code)


store = EventStore(os.path.join(tempfile.mkdtemp(), "edge.db"))
for i in (1, 2, 3):
    store.add({"n": i})
chegaram = []


def api_recusa_o_1(p):
    if p["n"] == 1:
        raise ErroHTTP(409)
    chegaram.append(p["n"])


assert store.flush(api_recusa_o_1) == 2 and chegaram == [2, 3] and store.pendentes() == 0 and store.rejeitados() == 1
for codigo in (500, 503, 408, 429):  # servidor/timeout/excesso: mantém pendente e para, para tentar depois
    store.add({"n": codigo})

    def falha(_):
        raise ErroHTTP(codigo)

    assert store.flush(falha) == 0 and store.pendentes() == 1 and store.rejeitados() == 1
    assert store.flush(chegaram.append) == 1
print("OK: estados do painel (CT01-CT04, CT13), rejeição 4xx, episódios, fila offline e reenvio, bocejo, Local_EventoFadiga e migração")
