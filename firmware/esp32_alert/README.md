# Firmware ESP32 — painel de alertas

MicroPython. Recebe um caractere de estado pela serial (`0`-`3`) e aciona LED/buzzer.
Não roda o modelo de IA — só reage a um comando já decidido pela aplicação Python.

| Estado | Significado     | LED       | Buzzer            |
|--------|------------------|-----------|--------------------|
| `0`    | Atento           | Verde     | Desligado          |
| `1`    | Fadiga leve      | Amarelo   | Desligado          |
| `2`    | Fadiga grave     | Vermelho  | Bipe (1000 Hz)     |
| `3`    | Dormindo         | Vermelho  | Contínuo (2000 Hz) |

## Pinagem (ver `diagram.json`)

- GPIO12 → LED verde (via resistor 220Ω)
- GPIO14 → LED amarelo (via resistor 220Ω)
- GPIO27 → LED vermelho (via resistor 220Ω)
- GPIO26 → Buzzer (PWM)

GPS NEO-6M (GY-GPS6MV2), opcional:

- VCC → 3V3 (ou VIN 5 V; o módulo tem regulador) · GND → GND
- TX do GPS → GPIO16 (RX2) · RX do GPS → GPIO17 (TX2) · UART2 a 9600 baud

O firmware lê as sentenças `$GPRMC`/`$GNRMC` (`gps.py`) e manda ao notebook `GPS,lat,lon` a cada 2 s quando há fix,
ou `GPS,sem_fix` quando o módulo fala NMEA mas ainda não achou satélites. Sem o módulo ligado, nada muda.
Primeiro fix: de ~30 s a alguns minutos, com a antena voltada para o céu (perto da janela ou ao ar livre).

GPIO12 é um strapping pin do ESP32 (influencia o modo de boot). Com um LED + resistor de
220Ω o risco é baixo, mas ao montar na placa física teste o boot com o circuito conectado
antes de dar como definitivo; se causar problema, mover para outro GPIO (ex. 25 ou 33).

## Testar no simulador Wokwi (sem a placa física)

1. Abrir https://wokwi.com/projects/new/micropython-esp32
2. Colar o conteúdo de `main.py` e `diagram.json` deste diretório no projeto.
3. Iniciar a simulação e abrir a aba "Serial Monitor".
4. Digitar `0`, `1`, `2` ou `3` e pressionar Enter — o painel deve reagir.

## Testar na placa física

Gravar o firmware MicroPython no ESP32 (uma vez, via `esptool`) e copiar `gps.py` e `main.py`
para a placa: `mpremote cp firmware/esp32_alert/gps.py :gps.py + cp firmware/esp32_alert/main.py :main.py`.
Testar o leitor NMEA no computador: `python firmware/esp32_alert/test_gps.py`.
Ver o GPS sem a aplicação: `mpremote` (abre o REPL serial) e esperar as linhas `GPS,...`. Depois, `hardware.py` na raiz do projeto Python
envia o mesmo protocolo (`"0"`-`"3"` + newline) pela porta serial USB.

## Teste de bancada (placa física)

`teste_hardware.py` (Arthur, 06/10/2026) acende cada LED por 1 s e toca o buzzer, sem depender
da serial nem da aplicação Python. Serve para validar a montagem antes de usar o `main.py`.
Rodar sem gravar na placa (o `main.py` é o único arquivo executado no boot):

```bash
mpremote run firmware/esp32_alert/teste_hardware.py
```

Resultado do teste na placa física (relatado pelo Arthur): funcionou. Evidência (foto/vídeo e
modelo exato da placa): anexar nos Apêndices.

## Medir a latência do alerta (placa física)

Com o firmware `main.py` rodando na placa e a placa no USB:

```bash
python latencia_esp32.py --n 50
```

Envia 50 comandos (estados 0-3 em sequência) e mede, para cada um, o tempo até a primeira linha de resposta do firmware. Grava `latencia_esp32.json` (média, mediana, p95). Não mede o tempo físico do LED/buzzer.
