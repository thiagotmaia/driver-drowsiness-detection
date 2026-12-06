# Driver Drowsiness Detection

Protótipo de detecção de sonolência em motoristas desenvolvido como Trabalho de Conclusão de Curso (vertente SmartCity). Uma webcam observa o motorista, um modelo YOLOv8n roda no notebook e classifica olhos abertos, olhos fechados e bocejo, um ESP32 aciona LEDs e buzzer, e os eventos de fadiga vão para uma API com PostgreSQL e um dashboard web de frota.

> Projeto acadêmico e experimental. Não é um dispositivo de segurança automotiva certificado nem substitui sistemas homologados de monitoramento de motoristas.

## Arquitetura

```text
Webcam -> main.py (OpenCV + YOLOv8n, detector.py)
            |-> estado de fadiga 0 a 3 (events.py)
            |-> alarme sonoro local (alert.py)
            |-> USB-serial -> ESP32: LEDs + buzzer + GPS NEO-6M (hardware.py, firmware/esp32_alert/)
            '-> fila SQLite edge.db -> API FastAPI + PostgreSQL (api/) -> dashboard React (dashboard/)
```

- A inferência roda no notebook (borda). O ESP32 só aciona o alerta físico e lê o GPS.
- O envio para a API ocorre em uma thread separada. Sem rede, os eventos ficam no `edge.db` e são reenviados depois.
- Estados do painel: `0` atento, `1` fadiga leve, `2` fadiga grave, `3` dormindo. Os limiares de tempo estão em `config.py`.

## Estrutura do repositório

| Caminho | Conteúdo |
|---|---|
| `main.py`, `detector.py`, `events.py`, `alert.py`, `hardware.py`, `config.py` | Aplicação de borda (cada arquivo tem um cabeçalho com finalidade, entradas e saídas) |
| `models/dmd_v2.pt` | Modelo usado pelo app (YOLOv8n treinado no DMD, versão v2) |
| `models/dmd_v1.pt`, `best.pt` | Versões anteriores (v1 e modelo inicial v0), mantidas para comparação |
| `firmware/esp32_alert/` | Firmware MicroPython do ESP32 (`main.py`, `gps.py`), teste de bancada e simulação Wokwi |
| `api/` | API REST, `schema.sql` (DDL), dados de exemplo e testes |
| `dashboard/` | Dashboard React + TypeScript (Vite) |
| `training/` | Preparação do dataset, treino, avaliação, baseline EAR/MAR e verificação do app |
| `training/kaggle/treino-dmd-v2.ipynb` | Notebook do Kaggle usado no treino do modelo v2 (GPU) |
| `runs/*.json`, `latencia_*.json(l)` | Resultados brutos dos experimentos (ver abaixo) |
| `benchmark.py`, `latencia_esp32.py`, `latencia_alerta.py` | Scripts de medição de desempenho |
| `docs/` | Guia do usuário, hardware e bancada, contrato da API, protocolo de captura e termo de consentimento |

## Instalação

Requisitos: Python 3.12 ou superior, Node.js 18 ou superior, PostgreSQL 16 (ou Docker) e, opcionalmente, um ESP32 com LEDs, buzzer e GPS NEO-6M.

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt -r api/requirements.txt
```

O MediaPipe só é usado na preparação do dataset e no baseline EAR/MAR. Ele fica em um ambiente separado (`.venv-mp`, Python 3.12, MediaPipe 0.10.21), porque o MediaPipe 1.0.1 aborta no macOS:

```bash
python3.12 -m venv .venv-mp && .venv-mp/bin/pip install -r training/requirements.txt mediapipe==0.10.21
```

## Execução

1. Banco e API (detalhes em [api/README.md](api/README.md)):

   ```bash
   docker compose up -d               # ou um PostgreSQL local com o banco drowsiness
   uvicorn main:app --app-dir api --port 8000
   ```

2. Dashboard (detalhes em [dashboard/README.md](dashboard/README.md)):

   ```bash
   cd dashboard && npm install && npm run dev
   ```

3. Firmware do ESP32 (uma vez; pinos e montagem em [docs/hardware.md](docs/hardware.md)):

   ```bash
   mpremote cp firmware/esp32_alert/gps.py :gps.py + cp firmware/esp32_alert/main.py :main.py
   ```

4. Aplicação de borda:

   ```bash
   python main.py
   ```

   Sem ESP32 conectado, o app roda sem o painel físico. Com `API_URL` vazio em `config.py`, o envio de eventos fica desativado.

O passo a passo completo, com solução de problemas, está no [guia do usuário](docs/guia_usuario.md). O contrato da API está em [docs/api_contract.md](docs/api_contract.md).

## Treino e avaliação

O dataset principal é o DMD (Driver Monitoring Dataset). Frames, vídeos e rótulos não são versionados, porque a licença do DMD (CC BY-NC-ND 4.0) não permite redistribuição. Para reproduzir:

```bash
.venv-mp/bin/python training/prepare_dmd.py --root <pasta_do_DMD>     # gera data/yolo
python training/train.py --device mps                                  # ou o notebook do Kaggle em training/kaggle/
python training/evaluate.py --weights models/dmd_v2.pt                 # precisão, recall, F1, mAP e matriz de confusão
python training/verify_app.py --root <pasta_do_DMD> --only <participantes_de_teste> --out runs/verify_app_v2.json
.venv-mp/bin/python training/baseline_ear_mar.py --root <pasta_do_DMD> --val <participantes> --test <participantes>
python benchmark.py --video teste.mp4 --frames 300 --out runs/benchmark_v2_cpu.json
```

Mais detalhes em [training/README.md](training/README.md).

## Resultados versionados

| Arquivo | O que contém |
|---|---|
| `runs/confusao_v2.json` | Matrizes de confusão do modelo v2 (validação e teste) |
| `runs/verify_app_v1.json`, `runs/verify_app_v2.json` | Decisão do app comparada à anotação humana do DMD nos participantes de teste |
| `runs/baseline_ear_mar.json`, `runs/baseline_ear_mar_frames.json` | Baseline geométrico EAR/MAR (MediaPipe) e medidas por frame |
| `runs/benchmark_v2_cpu.json` | Latência de inferência e FPS do v2 na CPU do notebook |
| `latencia_esp32*.json` | Latência do comando serial notebook -> ESP32 -> resposta |
| `latencia_alerta*.jsonl`, `latencia_alerta*.json` | Latência ponta a ponta do alerta (frame até resposta da placa), registros brutos e resumo |

Os arquivos com sufixo `_m5` foram medidos no notebook Apple M5. Os demais `latencia_*` foram medidos no notebook Windows da bancada.

## Testes

```bash
python test_events.py
python api/test_api.py                 # usa o banco drowsiness_test
python api/test_persistencia.py
python firmware/esp32_alert/test_gps.py
cd dashboard && npm run build
```

## Contribuição

Branches, Pull Requests, Conventional Commits e regras de dados e privacidade estão em [CONTRIBUTING.md](CONTRIBUTING.md).
