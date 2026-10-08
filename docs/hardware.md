# Hardware do protótipo (base da seção 2 do Guia do Usuário)

> Preencher os campos `____` com o que está na bancada real. Esta seção é eliminatória: pinout e esquemático precisam estar provados em bancada.

## 1. Placa
- Modelo exato (impresso na placa / vendedor): ____
- Chip USB-serial (CP210x ou CH340): ____   (ajustar `ESP32_USB_HINT` em `config.py`)
- Firmware: MicroPython versão ____ (`firmware/esp32_alert/main.py` gravado como `main.py`)

## 2. Lista de materiais (BOM)

| Componente | Modelo / part number exato | Quantidade | Tensão operacional | Função no circuito |
|---|---|---|---|---|
| Microcontrolador | ____ | 1 | 3,3 V (USB 5 V) | Recebe o estado pela serial e aciona o painel |
| LED verde | ____ | 1 | ____ | Motorista atento |
| LED amarelo | ____ | 1 | ____ | Fadiga leve |
| LED vermelho | ____ | 1 | ____ | Fadiga grave / dormindo |
| Resistor | ____ Ω | 3 | - | Limita a corrente de cada LED (diagrama: 220 Ω) |
| Buzzer | ____ (ativo ou passivo?) | 1 | ____ | Bipe a 1000 Hz (grave) e 2000 Hz (dormindo) via PWM |
| Módulo GPS | GY-GPS6MV2 (u-blox NEO-6M, antena cerâmica externa) | 1 | 3,3–5 V | Posição do veículo enviada com cada evento |
| Cabo USB | ____ | 1 | 5 V | Alimentação e serial com o notebook |
| Protoboard / jumpers | ____ | - | - | Ligações |

## 3. Pinagem

| Pino do ESP32 | Ligado a | Observação |
|---|---|---|
| GPIO12 | LED verde (via resistor) | pino de boot (strapping): confirmar que o boot funciona com o LED ligado |
| GPIO14 | LED amarelo (via resistor) | |
| GPIO27 | LED vermelho (via resistor) | |
| GPIO26 | Buzzer (PWM) | |
| GPIO16 (RX2) | TX do GPS | UART2, 9600 baud |
| GPIO17 (TX2) | RX do GPS | |
| 3V3 | VCC do GPS | ou VIN 5 V |
| GND | Cátodos dos LEDs, terra do buzzer e GND do GPS | |
| TX/RX (USB) | Notebook, 115200 baud | Serial do protocolo `0` a `3` |

## 4. Alimentação (medir com multímetro)
- Tensão em 3V3: ____ V; em 5V/USB: ____ V
- Corrente em repouso: ____ mA; com LED vermelho + buzzer ligados: ____ mA (pico)
- Fonte: USB do notebook / outra: ____. Considerações térmicas: ____

## 5. Esquemático
- Arquivo / foto: ____ (base: `firmware/esp32_alert/diagram.json` no Wokwi; **conferir se os resistores e o buzzer reais batem**)

## 6. Fixação mecânica / encapsulamento
- Como a montagem foi fixada e protegida: ____

## 7. Evidências (para o vídeo e os Apêndices)
- [ ] Foto geral da bancada
- [ ] Vídeo: cada estado 0 a 3 acionando LED e buzzer
- [ ] Vídeo: app (`python main.py`) fechando os olhos e o painel reagindo
- [ ] Foto do GPS ligado e tela com linhas `GPS,lat,lon` (fix obtido; anotar tempo até o 1º fix e local)
- [ ] Resultado de `python latencia_esp32.py --n 50` (arquivo `latencia_esp32.json`) e o computador usado

## 8. Procedimento de teste da placa
1. Gravar o firmware como `main.py` e reiniciar a placa.
2. Testar o protocolo sem câmera:
   `python -c "from hardware import AlertHardware; import time; h = AlertHardware(); [(h.send_state(s), time.sleep(2)) for s in '01230']"`
3. Medir a latência do comando: `python latencia_esp32.py --n 50`
4. Teste completo com a câmera: `python main.py`
