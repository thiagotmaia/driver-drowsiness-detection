MODEL_PATH = "best.pt"
CONF_THRESHOLD = 0.6

ALARM_SOUND = "alarm.wav"

# Nomes reais das classes retornadas pelo best.pt (confirmado inspecionando o
# checkpoint: treinado com Ultralytics 8.3.234 sobre um dataset "eye_dataset").
CLOSED_CLASS = "closed_eye"
OPEN_CLASS = "open_eye"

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
