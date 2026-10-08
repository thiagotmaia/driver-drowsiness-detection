import json
import time

import serial
from serial.tools import list_ports

import config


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
                # ponytail: readline bloqueia o laço só nas trocas de estado (~10 ms, EXP-005).
                resposta = self.connection.readline()
                if resposta.strip() == state.encode():  # eco do comando (REPL), não é a resposta do firmware
                    resposta = self.connection.readline()
                t_fim = time.perf_counter()
                linha = {"estado": state, "ms_frame_ate_resposta": (t_fim - t_frame) * 1000,
                         "ms_serial": (t_fim - t_envio) * 1000, "resposta": resposta.decode(errors="replace").strip(),
                         **(extra or {})}
                with open(config.ALERT_LATENCY_LOG, "a", encoding="utf-8") as f:
                    f.write(json.dumps(linha, ensure_ascii=False) + "\n")
        else:
            print(f"[hardware][dry-run] estado enviado ao ESP32: {state}")

    def close(self):
        if self.connection and self.connection.is_open:
            self.connection.close()
