"""Mede a latência do comando Python -> ESP32: do envio do estado até a primeira linha de resposta do firmware.

Mede escrita na serial USB + processamento no firmware + volta da resposta. Não mede o tempo físico do LED/buzzer.

    python latencia_esp32.py --n 50                 # detecta a placa sozinho
    python latencia_esp32.py --port /dev/cu.usbserial-0001 --n 50
"""
import argparse
import json
import statistics
import time

import serial

import config
from hardware import ler_resposta

ap = argparse.ArgumentParser()
ap.add_argument("--port", default="", help="porta serial; vazio = detectar a placa")
ap.add_argument("--n", type=int, default=50, help="número de comandos")
ap.add_argument("--wait", type=float, default=2.0, help="espera após abrir a porta (a placa reinicia ao abrir)")
ap.add_argument("--out", default="latencia_esp32.json")
args = ap.parse_args()

if args.port:
    ser = serial.serial_for_url(args.port, config.SERIAL_BAUDRATE, timeout=1)
else:
    from hardware import AlertHardware

    ser = AlertHardware().connection
    if ser is None:
        raise SystemExit("ESP32 não encontrado. Conecte a placa ou informe --port.")

time.sleep(args.wait)
ser.reset_input_buffer()

ms = []
for i in range(args.n):
    estado = "0123"[i % 4]
    t0 = time.perf_counter()
    ser.write((estado + "\n").encode())
    resposta = ler_resposta(ser, estado)  # pula eco do REPL e linhas "GPS,..."
    dt = (time.perf_counter() - t0) * 1000
    if not resposta:
        raise SystemExit(f"Sem resposta da placa ao comando {estado!r} (comando {i + 1}). Firmware 'main.py' está rodando?")
    ms.append(dt)
ser.close()

ms_sorted = sorted(ms)
out = {
    "comandos": len(ms), "porta": args.port or "auto", "baudrate": config.SERIAL_BAUDRATE,
    "latencia_ms": {"media": statistics.mean(ms), "mediana": statistics.median(ms), "p95": ms_sorted[max(int(0.95 * len(ms)) - 1, 0)],
                    "min": ms_sorted[0], "max": ms_sorted[-1]},
    "observacao": "Do envio até a 1ª linha de resposta; não inclui o tempo físico de LED/buzzer.",
}
json.dump(out, open(args.out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))
