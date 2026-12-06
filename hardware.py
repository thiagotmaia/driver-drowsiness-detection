"""Comunicação USB-serial com o ESP32 do painel de alerta.

Envia o estado de fadiga ("0" a "3" + quebra de linha) só quando ele muda e lê a
resposta do firmware. Também lê as linhas "GPS,lat,lon" do módulo NEO-6M ligado ao
ESP32 e guarda a última posição válida para os eventos. Sem placa conectada, o app
segue sem hardware (dry-run). Porta detectada por config.ESP32_USB_HINT ou, se houver
uma só porta serial, por ela.
Se config.ALERT_LATENCY_LOG estiver definido, grava a latência de cada troca de
estado em JSONL (resumo com latencia_alerta.py).
"""
import json
import time

import serial
from serial.tools import list_ports

import config


GPS_VALIDADE_S = 10  # posição mais velha que isso não vai no evento


def ler_resposta(ser, state):
    """Primeira linha do firmware que responde ao comando: pula o eco do REPL e as linhas "GPS,..." (até 5 linhas)."""
    for _ in range(5):
        linha = ser.readline()
        if not linha:
            return b""
        if linha.strip() != state.encode() and not linha.startswith(b"GPS,"):
            return linha
    return b""


def ler_linha_gps(linha):
    """b"GPS,-23.550000,-46.630000" -> (-23.55, -46.63); "GPS,sem_fix" ou outra linha -> None."""
    partes = linha.decode(errors="replace").strip().split(",")
    if len(partes) != 3 or partes[0] != "GPS":
        return None
    try:
        lat, lon = float(partes[1]), float(partes[2])
    except ValueError:
        return None
    return (lat, lon) if -90 <= lat <= 90 and -180 <= lon <= 180 else None


class AlertHardware:
    """
    Envia o estado de fadiga para o ESP32 via serial.
    Se a placa não estiver conectada, opera em modo dry-run: apenas loga
    o comando que seria enviado, sem quebrar a aplicação principal.
    """

    def __init__(self, port=None, baudrate=None):
        self.baudrate = baudrate or config.SERIAL_BAUDRATE
        self.port = port or self._detect_port()
        self.connection = None
        self._last_state = None
        self._gps = None  # (lat, lon, time.time() da leitura)

        if self.port:
            try:
                self.connection = serial.Serial(self.port, self.baudrate, timeout=1)
                print(f"[hardware] ESP32 conectado em {self.port}")
            except serial.SerialException as e:
                print(f"[hardware] Falha ao abrir {self.port} ({e}). Rodando em dry-run.")
        else:
            print("[hardware] Nenhum ESP32 encontrado. Rodando em dry-run.")

    def _detect_port(self):
        ports = list(list_ports.comports())

        for p in ports:
            if config.ESP32_USB_HINT.lower() in (p.description or "").lower():
                return p.device

        if len(ports) == 1:
            return ports[0].device

        return None

    def send_state(self, state, t_frame=None, extra=None):
        """t_frame (perf_counter da captura do frame) + config.ALERT_LATENCY_LOG: mede frame -> resposta do ESP32."""
        state = str(state)
        if state == self._last_state:
            return
        self._last_state = state

        if self.connection and self.connection.is_open:
            medir = config.ALERT_LATENCY_LOG and t_frame is not None
            if medir:
                self.connection.reset_input_buffer()  # descarta prints antigos do firmware
            t_envio = time.perf_counter()
            self.connection.write((state + "\n").encode("utf-8"))
            if medir:
                # O firmware imprime depois de acionar LED/buzzer: a resposta marca o acionamento (+ volta pela serial).
                # ponytail: readline bloqueia o laço só nas trocas de estado (~10 ms medidos).
                resposta = ler_resposta(self.connection, state)
                t_fim = time.perf_counter()
                linha = {"estado": state, "ms_frame_ate_resposta": (t_fim - t_frame) * 1000,
                         "ms_serial": (t_fim - t_envio) * 1000, "resposta": resposta.decode(errors="replace").strip(),
                         **(extra or {})}
                with open(config.ALERT_LATENCY_LOG, "a", encoding="utf-8") as f:
                    f.write(json.dumps(linha, ensure_ascii=False) + "\n")
        else:
            print(f"[hardware][dry-run] estado enviado ao ESP32: {state}")

    def poll_gps(self):
        """Lê, sem bloquear, as linhas que o firmware já mandou e guarda a última posição GPS. Chamar a cada frame."""
        if not (self.connection and self.connection.is_open):
            return
        while self.connection.in_waiting:
            pos = ler_linha_gps(self.connection.readline())
            if pos:
                self._gps = (*pos, time.time())

    def localizacao(self):
        """{"latitude", "longitude"} da última posição com menos de GPS_VALIDADE_S; None sem GPS ou sem fix."""
        if self._gps and time.time() - self._gps[2] <= GPS_VALIDADE_S:
            return {"latitude": self._gps[0], "longitude": self._gps[1]}
        return None

    def close(self):
        if self.connection and self.connection.is_open:
            self.connection.close()
