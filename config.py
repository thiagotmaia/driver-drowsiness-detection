"""Parâmetros da aplicação de borda (modelo, limiares de tempo, serial, API e fila local).

Lido por main.py, detector.py, events.py, alert.py e hardware.py.
"""

MODEL_PATH = "models/dmd_v2.pt"
CONF_THRESHOLD = 0.6

ALARM_SOUND = "alarm.wav"

# Classes do modelo models/dmd_v2.pt (treino v2: olhos_abertos, olhos_fechados, bocejo, cabeca_inclinada).
CLOSED_CLASS = "olhos_fechados"
OPEN_CLASS = "olhos_abertos"
YAWN_CLASS = "bocejo"
# Bocejo: só vira evento se durar pelo menos YAWN_MIN_TIME (s). Valor inicial, não validado.
YAWN_MIN_TIME = 1.0

# Níveis de fadiga (tempo contínuo de olhos fechados, em segundos).
# BLINK_IGNORE_TIME: abaixo disso é piscada natural, não conta como fadiga (estado 0).
# ATTENTION_TIME: acima disso, fadiga leve / possível microssono, referência: 1500 ms
#                 citados no TCI (estado 1 -> 2).
# ALERT_TIME: acima disso, estado crítico (dormindo) e o alarme sonoro é acionado (estado 2 -> 3).
BLINK_IGNORE_TIME = 0.3
ATTENTION_TIME = 1.5
ALERT_TIME = 4

# Comunicação com o ESP32.
SERIAL_BAUDRATE = 115200
ESP32_USB_HINT = "CP210"  # ajustar para o chip USB-serial real da placa (ex.: "CH340")

# Latência do alerta (Tabela 3 do TCI): arquivo JSONL com uma linha por troca de estado; vazio desativa.
# Resumo: python latencia_alerta.py
ALERT_LATENCY_LOG = "latencia_alerta.jsonl"

# Envio de eventos para a API (vazio desativa). Eventos ficam em EDGE_DB até serem enviados.
API_URL = "http://localhost:8000"
DEVICE_ID = "EDGE-YOLO-001"
EDGE_DB = "edge.db"
