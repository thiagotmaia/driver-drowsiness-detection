"""Teste de bancada do ESP32: acende cada LED e toca o buzzer em sequência.

Serve para conferir a montagem antes de gravar o main.py. Pinos iguais aos do firmware.
"""

from machine import Pin, PWM
import time

# Configuração dos Pinos
led_verde = Pin(12, Pin.OUT)
led_amarelo = Pin(14, Pin.OUT)
led_vermelho = Pin(27, Pin.OUT)

# Configuração do Buzzer com PWM para controle de som
buzzer = PWM(Pin(26))
buzzer.duty(0) # Garante que inicie silencioso

print("Iniciando teste de hardware...")

# 1. Testa LED Verde (Atento)
print("LED Verde - Ligado")
led_verde.value(1)
time.sleep(1)
led_verde.value(0)

# 2. Testa LED Amarelo (Fadiga Leve)
print("LED Amarelo - Ligado")
led_amarelo.value(1)
time.sleep(1)
led_amarelo.value(0)

# 3. Testa LED Vermelho (Fadiga Grave)
print("LED Vermelho - Ligado")
led_vermelho.value(1)
time.sleep(1)
led_vermelho.value(0)

# 4. Testa Buzzer
print("Buzzer - Tocando")
buzzer.freq(1000) # Frequência do som (1000Hz)
buzzer.duty(300)  # Volume (0 a 1023)
time.sleep(1)
buzzer.duty(0)    # Desliga o som

print("Teste concluído com sucesso!")
