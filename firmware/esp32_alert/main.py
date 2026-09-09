from machine import Pin, PWM
import sys

# Configuração dos pinos físicos dos LEDs e do Buzzer
led_verde = Pin(12, Pin.OUT)     # Indica motorista Atento
led_amarelo = Pin(14, Pin.OUT)   # Indica Fadiga Leve
led_vermelho = Pin(27, Pin.OUT)  # Indica Fadiga Grave ou Sono Profundo
buzzer = PWM(Pin(26))            # Alarme sonoro via modulação (PWM)
buzzer.duty(0)                   # Começa em silêncio (volume 0)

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


def ler_comando_serial():
    """
    Lê uma linha da entrada serial (USB no hardware real, Serial Monitor no Wokwi)
    e retorna o estado limpo, ou None se não houver dado.
    """
    linha = sys.stdin.readline()
    if not linha:
        return None
    return linha.strip()


print("ESP32 Inicializado. Aguardando comandos via Serial (0-3)...")
atualizar_painel_fisico(ESTADO_ATENTO)

while True:
    comando = ler_comando_serial()
    if comando:
        atualizar_painel_fisico(comando)
