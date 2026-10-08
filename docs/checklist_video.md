# Checklist do vídeo de qualificação (8–15 min)

Regras eliminatórias: **vertente SmartCity dita e escrita no início**; **todos os integrantes falam** (nome completo + função); bancada real funcionando. Link público ou não listado.

## Antes de gravar

- [ ] Banco limpo, sem eventos sintéticos: `dropdb drowsiness && createdb drowsiness` (a API recria tabelas e cadastros ao subir). Não rodar `api/seed.py`.
- [ ] `config.py`: `MODEL_PATH = "models/dmd_v2.pt"`; opcional `ALERT_LATENCY_LOG = "latencia_alerta.jsonl"`
- [ ] `dashboard/.env`: `VITE_USE_MOCK=false`
- [ ] Firmware `main.py` gravado no ESP32, LED verde aceso ao ligar
- [ ] Testes passando (mostrar no vídeo é opcional): `python test_events.py`, `python api/test_api.py`, `python api/test_persistencia.py`
- [ ] Abrir em abas: Swagger (`localhost:8000/docs`), dashboard (`localhost:5173`), notebook do Kaggle, figuras de `~/Documents/tcc/kaggle_v2/runs/dmd_v2/`
- [ ] **Não mostrar** `*_batch*.jpg` (rostos do DMD, licença ND); mostrar só gráficos e matriz de confusão

## 0–2 min — Identificação

- [ ] Slide/título com **"Vertente: SmartCity"**
- [ ] Cada integrante: nome completo + função (____)
- [ ] Problema e objetivo em 1 frase

## 2–6 min — Arquitetura IoT com bancada real

- [ ] Diagrama em camadas (Guia, seção 1)
- [ ] Câmera na bancada: ESP32, LEDs, buzzer, cabo USB; apontar cada pino (GPIO12/14/27/26)
- [ ] Teste do protocolo sem câmera, mostrando os LEDs trocando:
  `python -c "from hardware import AlertHardware; import time; h = AlertHardware(); [(h.send_state(s), time.sleep(2)) for s in '01230']"`
- [ ] Latência serial: `python latencia_esp32.py --n 50` (EXP-005)
- [ ] GPS: módulo ligado ao ESP32 (GPIO16/17), linhas `GPS,lat,lon` no terminal (`mpremote`), perto da janela

## 6–10 min — IA

- [ ] Dataset DMD, rótulos e divisão por participante (`training/prepare_dmd.py`)
- [ ] Notebook de treino no Kaggle (`training/kaggle/treino-dmd-v2.ipynb`) e log das 100 épocas
- [ ] `results.png` (curvas de loss/mAP) e `confusion_matrix.png`
- [ ] `runs/avaliacao_v2/test/metricas.json` (P/R/F1/mAP por classe)
- [ ] Limitação: `cabeca_inclinada` sem dados de treino

## 10+ min — Demo ponta a ponta

1. [ ] Terminal 1: `uvicorn main:app --app-dir api --port 8000`
2. [ ] Terminal 2: `cd dashboard && npm run dev` (dashboard na tela, "API Online")
3. [ ] Terminal 3: `python main.py` (ESP32 conectado)
4. [ ] Fechar os olhos ~2 s: amarelo → vermelho + bipe; reabrir → evento "médio" aparece no dashboard
5. [ ] Fechar os olhos > 4 s: alarme contínuo; evento "alto" com alerta emitido
6. [ ] Bocejar > 1 s: evento de bocejo no dashboard
7. [ ] Queda de conexão: parar a API (Ctrl+C) → fechar os olhos → app avisa "evento guardado em edge.db" → subir a API → evento chega no dashboard
8. [ ] Mostrar o registro no banco: `psql drowsiness -c "SELECT id_evento, data_hora, tipo_evento, nivel_fadiga, alerta_emitido FROM evento_fadiga ORDER BY id_evento DESC LIMIT 5"`
9. [ ] Status da Frota: veículo em viagem, motorista e pin no mapa com a posição do GPS (`GET /api/v1/frota`)
10. [ ] Exportar para Excel no dashboard
11. [ ] Se `ALERT_LATENCY_LOG` ligado: `python latencia_alerta.py` (latência frame → LED, Tabela 3)

## Depois

- [ ] Duração entre 8 e 15 min
- [ ] Link (não listado) no PDF e no TCC: ____
