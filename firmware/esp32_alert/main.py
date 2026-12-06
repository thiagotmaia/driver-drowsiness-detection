"""Firmware MicroPython do ESP32: painel físico de alerta.

Lê pela USB-serial o estado enviado pelo notebook ("0" atento, "1" fadiga leve,
"2" fadiga grave, "3" dormindo), acende os LEDs (pinos 12, 14 e 27), aciona o buzzer
(PWM no pino 26) e responde com uma linha de texto. Lê o GPS NEO-6M pela UART2
(RX 16, TX 17) e envia "GPS,lat,lon" ou "GPS,sem_fix" ao notebook.
Gravação: mpremote cp gps.py :gps.py + cp main.py :main.py (ver docs/hardware.md).
"""

from machine import Pin, PWM, UART
import select
import sys
import time

from gps import ler_rmc

# Configuração dos pinos físicos dos LEDs e do Buzzer
led_verde = Pin(12, Pin.OUT)     # Indica motorista Atento
led_amarelo = Pin(14, Pin.OUT)   # Indica Fadiga Leve
led_vermelho = Pin(27, Pin.OUT)  # Indica Fadiga Grave ou Sono Profundo
buzzer = PWM(Pin(26))            # Alarme sonoro via modulação (PWM)
buzzer.duty(0)                   # Começa em silêncio (volume 0)

# GPS NEO-6M (GY-GPS6MV2): TX do módulo -> GPIO16 (RX2), RX do módulo -> GPIO17 (TX2), 9600 baud.
# Sem o módulo ligado nada chega na UART2 e o painel funciona igual.
gps_uart = UART(2, baudrate=9600, rx=16, tx=17)
GPS_INTERVALO_MS = 2000  # posição enviada ao notebook a cada 2 s (linha "GPS,lat,lon")

ESTADO_ATENTO = "0"
ESTADO_FADIGA_LEVE = "1"
ESTADO_FADIGA_GRAVE = "2"
ESTADO_DORMINDO = "3"


def atualizar_painel_fisico(estado):
    """
    Controla os alertas luminosos e sonoros no painel do veículo.
    Estados:
      '0' = Atento (Verde ligado, som desligado)
      '1' = Fadiga Leve (Amarelo ligado, som desligado)
      '2' = Fadiga Grave (Vermelho ligado, bipe intermitente)
      '3' = Dormindo (Vermelho ligado, alarme contínuo estridente)
    """
    if estado == ESTADO_ATENTO:
        led_verde.on()
        led_amarelo.off()
        led_vermelho.off()
        buzzer.duty(0)
        print("Painel: Motorista Atento. LEDs normais.")

    elif estado == ESTADO_FADIGA_LEVE:
        led_verde.off()
        led_amarelo.on()
        led_vermelho.off()
        buzzer.duty(0)
        print("Painel: Alerta de Fadiga Leve.")

    elif estado == ESTADO_FADIGA_GRAVE:
        led_verde.off()
        led_amarelo.off()
        led_vermelho.on()
        buzzer.freq(1000)
        buzzer.duty(512)
        print("Painel ALERTA: Fadiga Grave detectada!")

    elif estado == ESTADO_DORMINDO:
        led_verde.off()
        led_amarelo.off()
        led_vermelho.on()
        buzzer.freq(2000)
        buzzer.duty(512)
        print("Painel PERIGO: Condutor dormindo ao volante!")

    else:
        print("Comando desconhecido recebido:", estado)


entrada = select.poll()
entrada.register(sys.stdin, select.POLLIN)


def ler_comando_serial():
    """
    Lê uma linha da entrada serial (USB no hardware real, Serial Monitor no Wokwi)
    e retorna o estado limpo, ou None se não houver dado. Não bloqueia: o laço também lê o GPS.
    """
    if not entrada.poll(10):
        return None
    linha = sys.stdin.readline()
    if not linha:
        return None
    return linha.strip()


gps_buffer = b""
gps_posicao = None
gps_recebendo = False
gps_ultimo_envio = time.ticks_ms()


def ler_gps():
    """Acumula bytes da UART2 e guarda a última posição válida das sentenças RMC."""
    global gps_buffer, gps_posicao, gps_recebendo
    if not gps_uart.any():
        return
    gps_buffer += gps_uart.read()
    linhas = gps_buffer.split(b"\n")
    gps_buffer = linhas.pop()[-200:]  # resto sem quebra de linha; limita se chegar lixo sem "\n"
    for linha in linhas:
        gps_recebendo = True
        try:
            pos = ler_rmc(linha.decode())
        except Exception:  # bytes corrompidos na UART
            pos = None
        if pos:
            gps_posicao = pos


print("ESP32 Inicializado. Aguardando comandos via Serial (0-3)...")
atualizar_painel_fisico(ESTADO_ATENTO)

while True:
    comando = ler_comando_serial()
    if comando:
        atualizar_painel_fisico(comando)
    ler_gps()
    if time.ticks_diff(time.ticks_ms(), gps_ultimo_envio) >= GPS_INTERVALO_MS:
        gps_ultimo_envio = time.ticks_ms()
        if gps_posicao:
            print("GPS,%.6f,%.6f" % gps_posicao)
            gps_posicao = None  # só reenvia quando chegar uma nova posição válida
        elif gps_recebendo:
            print("GPS,sem_fix")  # módulo ligado e falando NMEA, mas ainda sem satélites
