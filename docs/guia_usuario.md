# Guia do Usuário — Detecção de Fadiga de Motoristas com Edge AI e IoT

**Vertente: SmartCity** (segurança viária e telemetria de frota em mobilidade urbana)

Integrantes: ____ (nome completo — função)

> Rascunho técnico gerado a partir do repositório (08/10/2026). Campos `____` dependem da bancada real e devem ser preenchidos pelo grupo. Revisar tudo antes de exportar para PDF.

---

## 1. Ecossistema e arquitetura em camadas

| Camada | Componente | Onde roda | Código |
|---|---|---|---|
| Percepção (sensor) | Câmera do notebook (webcam), OpenCV | Notebook | `main.py` |
| Borda (Edge AI) | YOLOv8n (`models/dmd_v2.pt`) + motor de fadiga por tempo de olhos fechados e duração de bocejo | Notebook (CPU) | `detector.py`, `main.py`, `events.py`, `config.py` |
| Atuação e sensores (IoT) | ESP32 com MicroPython: LEDs verde/amarelo/vermelho, buzzer e GPS NEO-6M | ESP32 (USB) | `firmware/esp32_alert/main.py`, `firmware/esp32_alert/gps.py`, `hardware.py` |
| Armazenamento em borda | SQLite `edge.db`, tabela `Local_EventoFadiga` (fila offline) | Notebook | `events.py` |
| Transmissão | HTTP/JSON, `POST /api/v1/eventos` (thread separada, não bloqueia a inferência) | Notebook → servidor | `events.py` |
| Backend | FastAPI | Servidor (local no protótipo) | `api/main.py` |
| Banco | PostgreSQL 16 (motorista, veiculo, dispositivo, viagem, evento_fadiga, alerta) | Servidor | `api/schema.sql` |
| Apresentação | Dashboard React + Vite (atualiza a cada 3 s, exporta para Excel) | Navegador | `dashboard/` |

Fluxo de dados:

```text
Webcam -> OpenCV -> YOLOv8n -> motor de fadiga --serial "0".."3"--> ESP32 (LED/buzzer)
                                     ^                                   |
                                     +------- serial "GPS,lat,lon" <---- GPS NEO-6M (UART2)
                                     |
                                     v
                      edge.db (Local_EventoFadiga) --HTTP POST--> FastAPI -> PostgreSQL -> Dashboard
```

Estados enviados ao ESP32 (tempo contínuo de olhos fechados, `config.py`):

| Estado | Condição | LED | Buzzer |
|---|---|---|---|
| `0` Atento | olhos abertos ou fechados < 0,3 s (piscada) | verde | desligado |
| `1` Fadiga leve | 0,3 s a 1,5 s | amarelo | desligado |
| `2` Fadiga grave | 1,5 s a 4 s | vermelho | bipe 1000 Hz |
| `3` Dormindo | ≥ 4 s | vermelho | contínuo 2000 Hz + alarme no notebook |

Diagrama em camadas (figura): ____

---

## 2. Hardware: BOM, pinout, esquemático, alimentação e fixação

Fonte única: [`docs/hardware.md`](hardware.md) (preencher lá e copiar para cá).

### 2.1 Lista de materiais

| Componente | Modelo / part number | Qtd | Tensão | Função |
|---|---|---|---|---|
| Microcontrolador ESP32 | ____ | 1 | 3,3 V (USB 5 V) | Recebe o estado pela serial e aciona o painel |
| LED verde | ____ | 1 | ____ | Atento |
| LED amarelo | ____ | 1 | ____ | Fadiga leve |
| LED vermelho | ____ | 1 | ____ | Fadiga grave / dormindo |
| Resistor | ____ Ω | 3 | - | Limita corrente dos LEDs |
| Buzzer | ____ (ativo/passivo) | 1 | ____ | Alarme (PWM) |
| Módulo GPS | GY-GPS6MV2 (u-blox NEO-6M) | 1 | 3,3–5 V | Posição do veículo nos eventos |
| Cabo USB | ____ | 1 | 5 V | Alimentação e serial |
| Notebook com webcam | ____ | 1 | - | Captura e inferência |

### 2.2 Pinout

| Pino ESP32 | Ligado a |
|---|---|
| GPIO12 | LED verde (via resistor) — pino de boot (strapping), testado em bancada: ____ |
| GPIO14 | LED amarelo (via resistor) |
| GPIO27 | LED vermelho (via resistor) |
| GPIO26 | Buzzer (PWM) |
| GPIO16 (RX2) | TX do GPS (9600 baud) |
| GPIO17 (TX2) | RX do GPS |
| 3V3 | VCC do GPS |
| GND | Cátodos dos LEDs, terra do buzzer e GND do GPS |
| USB (TX/RX) | Notebook, 115200 baud |

### 2.3 Esquemático

Base: `firmware/esp32_alert/diagram.json` (Wokwi). Esquemático/foto da montagem real: ____

### 2.4 Alimentação

USB do notebook. Tensão 3V3: ____ V; 5V: ____ V. Corrente repouso: ____ mA; pico (LED vermelho + buzzer): ____ mA.

### 2.5 Fixação mecânica

____

---

## 3. Instalação do software

### 3.1 Versões usadas no protótipo

| Item | Versão |
|---|---|
| macOS (notebook de desenvolvimento) | ____ |
| Python (app e API) | 3.14.7 |
| ultralytics (app) | 8.4.144 |
| torch (app) | 2.14.0 |
| numpy | 2.5.3 |
| pyserial | 3.5 |
| requests | 2.34.2 |
| fastapi | 0.142.2 |
| uvicorn | 0.54.0 |
| psycopg | 3.3.6 |
| PostgreSQL | 16.15 (Homebrew) |
| Node.js (dashboard) | 18 ou superior (testado em 24.20.0) |
| MicroPython no ESP32 | ____ |
| Treino (Kaggle) | Python 3.13.15, PyTorch 2.11.0+cu128, ultralytics 8.4.174 |

> Antes de exportar o PDF, gerar o `pip freeze > requirements.lock.txt` na máquina da demo e conferir as versões acima.

### 3.2 Aplicação de borda (notebook)

```bash
git clone <repositório> && cd driver-drowsiness-detection
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

`config.py`: `MODEL_PATH = "models/dmd_v2.pt"`, `ESP32_USB_HINT` (chip USB-serial da placa: `CP210` ou `CH340`), `API_URL`, `DEVICE_ID = "EDGE-YOLO-001"`.

### 3.3 Firmware do ESP32 (flashing)

1. Gravar o MicroPython na placa (uma vez): `esptool.py --chip esp32 erase_flash` e `esptool.py --chip esp32 write_flash -z 0x1000 <firmware-micropython>.bin` (arquivo e versão: ____).
2. Testar a montagem: `mpremote run firmware/esp32_alert/teste_hardware.py`
3. Copiar o firmware: `mpremote cp firmware/esp32_alert/gps.py :gps.py + cp firmware/esp32_alert/main.py :main.py` e reiniciar a placa.
4. Testar o protocolo sem câmera:
   `python -c "from hardware import AlertHardware; import time; h = AlertHardware(); [(h.send_state(s), time.sleep(2)) for s in '01230']"`

### 3.3.1 Conectividade (Wi-Fi / MQTT)

Não se aplica a este protótipo: o ESP32 não usa Wi-Fi nem MQTT. Ele se comunica com o notebook (dispositivo de borda) por **serial USB a 115200 baud** (protocolo de texto `0`–`3` + quebra de linha; respostas do painel e linhas `GPS,lat,lon`). O notebook envia os eventos ao backend por **HTTP/REST (JSON)**, configurado em `config.API_URL`. Não há credenciais de rede a configurar no firmware.

### 3.4 Banco de dados (DDL)

```bash
brew install postgresql@16 && brew services start postgresql@16 && createdb drowsiness
cp api/.env.example api/.env   # DATABASE_URL=postgresql://localhost/drowsiness
```

A API cria as tabelas ao subir (`api/schema.sql`) e cadastra motorista, veículo, dispositivo `EDGE-YOLO-001` e uma viagem aberta (`api/seed_base.sql`, dados fictícios de exemplo).

### 3.5 API

```bash
pip install -r api/requirements.txt
uvicorn main:app --app-dir api --port 8000      # Swagger: http://localhost:8000/docs
```

### 3.6 Dashboard

```bash
cd dashboard && cp .env.example .env            # VITE_API_URL=http://localhost:8000, VITE_USE_MOCK=false
npm install && npm run dev                      # http://localhost:5173
```

### 3.7 Execução ponta a ponta

Ordem: PostgreSQL → API → dashboard → ESP32 no USB → `python main.py`. ESC encerra o app.

### 3.8 Testes automatizados

```bash
python test_events.py              # episódios, fila offline, Local_EventoFadiga
python api/test_api.py             # contrato da API, regras de negócio
python api/test_persistencia.py    # Tabela 5: persistência após quebra de conexão
python firmware/esp32_alert/test_gps.py  # leitor NMEA do GPS e leitura no notebook
```

---

## 4. Módulo de IA

### 4.1 Dataset

- **Fonte:** DMD — Driver Monitoring Dataset (Vicomtech), repositório Drowsiness, sessão s5, câmera "face", RGB 1280×720. Licença CC BY-NC-ND 4.0 (frames e rótulos não são redistribuídos). Referência: Ortega et al., 2020 (conferir na fonte primária).
- **Rótulos:** classe = anotação humana do DMD (Eyes state, Yawning); caixa = landmarks faciais do MediaPipe. Script: `training/prepare_dmd.py`.
- **Divisão por participante** (sem vazamento entre conjuntos): treino 11.573 imagens (8 participantes), validação 2.810 (3), teste 1.570 (2).
- **Instâncias:** validação 3.620 / 1.784 / 375 e teste 2.130 / 938 / 187 (olhos_abertos / olhos_fechados / bocejo).
- **Classe `cabeca_inclinada`:** prevista no TCI, sem exemplos no treino v2.

### 4.2 Modelo e hiperparâmetros

YOLOv8n pré-treinado (3.006.428 parâmetros, 8,1 GFLOPs), 640 px, batch 16, 100 épocas, `optimizer=auto`, mosaic 1.0 (close_mosaic 10), rotação ±5°, flip horizontal 0,5, hsv_v 0,4, seed 0, AMP. GPU do Kaggle, 2,586 h. Notebook: `training/kaggle/treino-dmd-v2.ipynb`; código: `training/train.py`, `training/evaluate.py`.

### 4.3 Métricas (conjunto de teste, valores brutos)

| Classe | Precision | Recall | F1 | mAP@0.5 |
|---|---|---|---|---|
| olhos_abertos | 0,937 | 1,000 | 0,968 | 0,993 |
| olhos_fechados | 0,995 | 0,898 | 0,944 | 0,993 |
| bocejo | 0,930 | 0,999 | 0,964 | 0,968 |
| **Geral** | 0,954 | 0,966 | — | 0,985 (mAP@0.5:0.95 0,824) |

Latência de inferência (GPU do Kaggle): média 5,5 ms, p95 6,1 ms. Na CPU do notebook (Apple M5, na bateria, 300 frames de um vídeo de teste do DMD): média 15,2 ms, p95 16,1 ms; 62,3 FPS só de detecção (`benchmark.py`, `runs/benchmark_v2_cpu.json`).

Verificação da decisão do app contra a anotação humana do DMD nos 2 participantes de teste (`training/verify_app.py`, `runs/verify_app_v2.json`): olhos fechados precisão 1,000 / recall 0,837; bocejo precisão 0,882 / recall 0,669.

Figuras: `results.png`, `confusion_matrix.png`, `BoxF1_curve.png` (em `~/Documents/tcc/kaggle_v2/runs/`). **Atenção:** `*_batch*.jpg` contêm rostos do DMD e não podem ser publicados.

### 4.4 Declaração de uso de IA assistiva

O uso de IA assistiva está declarado no Apêndice I do trabalho escrito.

---

## 5. Operação e troubleshooting

### 5.1 Partida e verificação

1. Subir PostgreSQL, API e dashboard (seção 3.7); conferir `http://localhost:8000/api/v1/metricas/resumo` (JSON) e o dashboard com "API Online".
2. Conectar o ESP32 por USB: o LED verde acende (estado 0) e, ao abrir o app, o terminal mostra `[hardware] ESP32 conectado em <porta>` (handshake da serial).
3. GPS (se instalado): com a antena voltada para o céu, aguardar o primeiro fix; sem fix, o evento segue sem `localizacao`.
4. Calibração: não há calibração de sensor. Os parâmetros ajustáveis ficam em `config.py`: `CONF_THRESHOLD` (0,6), `BLINK_IGNORE_TIME` (0,3 s), `ATTENTION_TIME` (1,5 s), `ALERT_TIME` (4 s), `YAWN_MIN_TIME` (1,0 s). Posicionar a câmera de frente para o rosto, com o rosto inteiro no quadro e luz frontal.

### 5.2 Operação

1. Com a etapa 5.1 concluída, rodar `python main.py`: a janela mostra o vídeo e a barra de tempo de olhos fechados.
2. Fechar os olhos: amarelo (> 0,3 s), vermelho com bipe (> 1,5 s), alarme contínuo (> 4 s).
3. Ao reabrir os olhos, o evento aparece no dashboard em até ~3 s (com a API no ar), com nível, duração e confiança.
4. No dashboard: cards por nível, feed de alertas, gráficos por hora e exportação para Excel; `GET /api/v1/frota` traz veículo, motorista e última posição do GPS.

### 5.3 Sintoma → causa → correção

| Sintoma | Causa provável | Correção |
|---|---|---|
| `[hardware] Nenhum ESP32 encontrado. Rodando em dry-run.` | Placa desconectada ou chip USB-serial diferente de `ESP32_USB_HINT` | Conferir cabo; ajustar `ESP32_USB_HINT` em `config.py` (`CP210` ou `CH340`) |
| LEDs não reagem, mas a porta abre | Firmware `main.py` não está na placa | `mpremote cp firmware/esp32_alert/main.py :main.py` e reiniciar |
| Placa não inicializa com o circuito ligado | GPIO12 é pino de boot | Mover o LED verde para GPIO25 ou 33 e ajustar o firmware |
| `[events] API indisponível: N evento(s) guardado(s)` | API ou PostgreSQL fora | Subir a API; os eventos são reenviados sozinhos a cada 5 s |
| `[events] API recusou o evento local N (HTTP 404/409)`; evento não aparece no dashboard | Dispositivo não cadastrado/inativo (404) ou sem viagem aberta para o veículo (409, RN05) | Cadastrar `EDGE-YOLO-001` ativo e uma viagem aberta. O evento recusado fica no `edge.db` com `sincronizado = 2` (não é apagado) e a fila segue |
| Dashboard "API Offline" | API fora ou URL errada | Abrir `http://localhost:8000/api/v1/metricas/resumo`; conferir `VITE_API_URL` |
| Dashboard mostra selo SINTÉTICO | Eventos de `api/seed.py` (`DEMO-*`) no banco | Não usar em resultados; recriar o banco antes da demo |
| Evento chega sem `localizacao` / pin não aparece | GPS sem fix (linhas `GPS,sem_fix`) ou posição com mais de 10 s | Antena voltada para o céu, perto da janela; aguardar o 1º fix (30 s a minutos) |
| Nenhuma linha `GPS,...` no `mpremote` | TX/RX do GPS invertidos, `gps.py` não copiado ou módulo sem alimentação | TX do GPS no GPIO16; `mpremote cp ... gps.py :gps.py`; LED do módulo pisca com fix |
| Câmera não abre | Permissão de câmera do macOS para o terminal | Ajustes do Sistema → Privacidade → Câmera |
| ____ | ____ | ____ |

### 5.4 Desligamento seguro

1. Encerrar o app com **ESC** (fecha câmera, alarme e porta serial). Eventos ainda não enviados ficam no `edge.db` e são reenviados na próxima execução.
2. Desconectar o ESP32 do USB (sem gravação em andamento; não há dados na placa).
3. Encerrar o dashboard e a API com **Ctrl+C**; parar o PostgreSQL com `brew services stop postgresql@16` se não for usado.

### 5.5 Manutenção preventiva

| Item | Rotina |
|---|---|
| Backup do banco | `pg_dump drowsiness > backup_AAAA-MM-DD.sql` antes de mudanças no schema ou na demo |
| Fila do edge | `sqlite3 edge.db "SELECT sincronizado, COUNT(*) FROM Local_EventoFadiga GROUP BY 1"`: pendentes (0) e rejeitados (2) devem ser investigados |
| Firmware | Ao alterar `firmware/esp32_alert/`, regravar `gps.py` e `main.py` com `mpremote` e repetir `python latencia_esp32.py --n 50` |
| Modelo | Ao trocar o `.pt`, conferir as classes em `config.py` e rodar `training/verify_app.py` no conjunto de teste |
| Testes | `python test_events.py`, `python api/test_api.py`, `python api/test_persistencia.py`, `python firmware/esp32_alert/test_gps.py` |
| Hardware | Conferir jumpers, solda do GPS e cabo USB; limpar a lente da câmera |
