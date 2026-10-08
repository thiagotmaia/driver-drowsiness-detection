# Seção 6 (Resultados) — tabelas para o TC II

**Vertente: SmartCity.** Material de apoio: só números brutos e status, sem discussão (o ROTEIRO pede que a seção 6 apenas apresente). Cada tabela indica a fonte (EXP do `CONTEXTO_MESTRE_TCC.md` e arquivo). Análise, interpretação e conclusões são dos autores (declaração de IA). Conferir cada número contra o arquivo de origem antes de colar.

Modelo final: `models/dmd_v2.pt` (YOLOv8n, EXP-006). Participantes de teste: `gA_5` e `gZ_37` (DMD), nunca vistos no treino do v2.

---

## 6.1 Conjunto de dados

**Tabela R1 — Divisão do DMD por participante (v2).** Fonte: EXP-004, EXP-006, `data/yolo_v2/prepare_dmd_report.json`.

| Conjunto | Participantes | Imagens | olhos_abertos | olhos_fechados | bocejo | cabeca_inclinada |
|---|---|---|---|---|---|---|
| Treino | 8 | 11.573 | 16.594 | 6.022 | 1.429 | 0 (removida do pacote) |
| Validação | 3 (`gB_6`, `gB_9`, `gE_29`) | 2.810 | 3.620 | 1.784 | 375 | 0 |
| Teste | 2 (`gA_5`, `gZ_37`) | 1.570 | 2.130 | 938 | 187 | 0 |

Classe = anotação humana do DMD; caixa = landmarks do MediaPipe. Frames descartados na extração: 7 sem rosto; 1.103 de bocejo com MAR < 0,3.

## 6.2 Modelo de visão computacional

**Tabela R2 — Treinamento.** Fonte: EXP-006, `~/Documents/tcc/kaggle_v2/runs/dmd_v2/args.yaml`, `treino-dmd-v2.log`.

| Item | Valor |
|---|---|
| Arquitetura | YOLOv8n pré-treinado (3.006.428 parâmetros; 8,1 GFLOPs) |
| Entrada / batch / épocas | 640 px / 16 / 100 |
| Otimizador | `optimizer=auto` (log: MuSGD, lr 0,01, momentum 0,9) |
| Aumento de dados | mosaic 1,0 (desligado nas 10 últimas épocas), rotação ±5°, flip horizontal 0,5, hsv_v 0,4 |
| Semente / AMP | 0 / ligado |
| Hardware / tempo | GPU do Kaggle (CUDA) / 2,586 h |
| Software | Python 3.13.15, PyTorch 2.11.0+cu128, Ultralytics 8.4.174 |
| Melhor época (critério Ultralytics) | 51 (val: P 0,963; R 0,961; mAP@0,5 0,986; mAP@0,5:0,95 0,799) |

**Tabela R3 — Métricas gerais (evaluate.py).** Fonte: EXP-006, `runs/avaliacao_v2/{val,test}/metricas.json`.

| Conjunto | Imagens / instâncias | Precision | Recall | mAP@0,5 | mAP@0,5:0,95 |
|---|---|---|---|---|---|
| Validação | 2.810 / 5.779 | 0,963 | 0,960 | 0,986 | 0,800 |
| Teste | 1.570 / 3.255 | 0,954 | 0,966 | 0,985 | 0,824 |

**Tabela R4 — Métricas por classe.** Fonte: idem.

| Classe | Conjunto | Instâncias | Precision | Recall | F1 | mAP@0,5 |
|---|---|---|---|---|---|---|
| olhos_abertos | val | 3.620 | 0,929 | 0,985 | 0,956 | 0,987 |
| olhos_fechados | val | 1.784 | 0,995 | 0,949 | 0,971 | 0,990 |
| bocejo | val | 375 | 0,965 | 0,947 | 0,956 | 0,980 |
| olhos_abertos | teste | 2.130 | 0,937 | 1,000 | 0,968 | 0,993 |
| olhos_fechados | teste | 938 | 0,995 | 0,898 | 0,944 | 0,993 |
| bocejo | teste | 187 | 0,930 | 0,999 | 0,964 | 0,968 |
| cabeca_inclinada | — | 0 | não treinada | — | — | — |

**Tabela R5 — Matriz de confusão, teste (linhas = predito, colunas = real).** Fonte: EXP-007c, `runs/confusao_v2.json`. Figura: `runs/avaliacao_v2/test/confusion_matrix.png` (sem rostos).

| Predito \ Real | olhos_abertos | olhos_fechados | bocejo | cabeca_inclinada | fundo |
|---|---|---|---|---|---|
| olhos_abertos | 2.128 | 67 | 0 | 0 | 56 |
| olhos_fechados | 0 | 815 | 0 | 0 | 14 |
| bocejo | 0 | 0 | 185 | 0 | 14 |
| cabeca_inclinada | 0 | 0 | 0 | 0 | 0 |
| fundo | 2 | 56 | 2 | 0 | 0 |

**Tabela R6 — Decisão do app por frame contra a anotação do DMD (confiança 0,6; 1 frame a cada 3).** Fonte: EXP-007b, `training/verify_app.py`, `runs/verify_app_v2.json`.

| Participante | Sinal | VP | FP | FN | VN | Precisão | Recall | Acurácia |
|---|---|---|---|---|---|---|---|---|
| gA_5 | olhos fechados | 180 | 0 | 5 | 1.037 | 1,000 | 0,973 | 0,996 |
| gZ_37 | olhos fechados | 93 | 0 | 48 | 954 | 1,000 | 0,660 | 0,956 |
| Total | olhos fechados | 273 | 0 | 53 | 1.991 | 1,000 | 0,837 | 0,977 |
| gA_5 | bocejo | 52 | 7 | 15 | 1.148 | 0,881 | 0,776 | 0,982 |
| gZ_37 | bocejo | 53 | 7 | 37 | 998 | 0,883 | 0,589 | 0,960 |
| Total | bocejo | 105 | 14 | 52 | 2.146 | 0,882 | 0,669 | 0,972 |

**Tabela R7 — YOLOv8n × linha de base geométrica (EAR/MAR), mesmos 2.317 frames de teste.** Fonte: EXP-008, `training/baseline_ear_mar.py`, `runs/baseline_ear_mar.json`. Limiares EAR 0,185 e MAR 0,43 escolhidos só na validação.

| Método | Sinal | VP | FP | FN | VN | Precisão | Recall | F1 | Tempo/frame (CPU M5) |
|---|---|---|---|---|---|---|---|---|---|
| YOLOv8n (v2) | olhos fechados | 273 | 0 | 53 | 1.991 | 1,000 | 0,837 | 0,912 | 15,18 ms |
| EAR (MediaPipe) | olhos fechados | 317 | 32 | 9 | 1.959 | 0,908 | 0,972 | 0,939 | 6,50 ms |
| YOLOv8n (v2) | bocejo | 105 | 14 | 52 | 2.146 | 0,882 | 0,669 | 0,761 | 15,18 ms |
| MAR (MediaPipe) | bocejo | 90 | 8 | 67 | 2.152 | 0,918 | 0,573 | 0,706 | 6,50 ms |

## 6.3 Processamento em Edge AI (Tabela 3 do TCI)

**Tabela R8 — Indicadores de desempenho.** Fontes indicadas por linha.

| Indicador | Valor | Condição | Fonte |
|---|---|---|---|
| Latência de inferência | média 15,18 ms; p95 16,10 ms | v2, CPU Apple M5, na bateria, 300 frames de vídeo de teste do DMD | EXP-007a, `runs/benchmark_v2_cpu.json` |
| Latência de inferência | média 5,5 ms; p95 6,1 ms | v2, GPU do Kaggle, 195 imagens de teste | EXP-006 |
| Taxa de quadros (só detecção) | 62,3 FPS | v2, CPU M5, sem captura nem janela | EXP-007a |
| Taxa de quadros (laço completo do app) | 15,0 a 15,5 FPS | **modelo v1**, webcam, CPU do Mac | EXP-003 |
| Latência de inferência no app | 17,5 a 18,3 ms | **modelo v1**, webcam, CPU do Mac | EXP-003 |
| Latência do comando serial Python → ESP32 | média 10,07 ms; mediana 9,54; p95 13,20; mín. 7,76; máx. 15,68 (n = 50) | ESP32 física, 115200 baud, Windows | EXP-005, `latencia_esp32.json` |
| Latência do alerta (frame → LED/buzzer) | **pendente** | `ALERT_LATENCY_LOG` + `latencia_alerta.py`, placa física | — |

**Tabela R9 — Cenários experimentais (Tabela 4 do TCI).**

| ID | Cenário | Situação | Evidência |
|---|---|---|---|
| C1 | Iluminação ideal (FPS ≥ 30, latência ≤ 33 ms) | Executado | R8: inferência 15,18 ms; laço do app 15 FPS (v1) |
| C2 | Baixa iluminação (< 10 lux) | Não executado | — |
| C3 | Óculos | Não executado (YawDD indisponível, DEC-013) | — |
| C4 | Bocejo × fala | Não executado (DEC-013); bocejo sem fala medido no DMD | R6, R7 |
| C5 | Microssono > 1.500 ms, alerta ≤ 100 ms | **Pendente** (latência do alerta) | R8 |
| C6 | Inclinação da cabeça | Não executado (classe sem dados de treino) | R4 |

## 6.4 Comunicação com o backend (Tabela 5 do TCI)

**Tabela R10 — Testes de integração da API.** Fonte: `api/test_api.py`, `api/test_persistencia.py` (FastAPI + PostgreSQL 16.15 reais, executados em 08/10/2026).

| Componente | Método | Resultado esperado | Resultado obtido |
|---|---|---|---|
| `/api/v1/eventos` | POST | 201 Created | 201; `{"id_evento": n}` |
| `/api/v1/eventos/{id}` | GET | 200 com JSON íntegro | 200; JSON igual ao enviado (+ ids); 404 para id inexistente |
| Validação | POST | — | 422 (dados inválidos); 404 (dispositivo não cadastrado); 409 (sem viagem ativa, RN05) |
| PostgreSQL | Persistência após quebra de conexão | Registro armazenado e recuperável | API fora → evento em `Local_EventoFadiga` (sincronizado = 0) → API volta → 201 → API reiniciada → GET 200 |
| Fila do edge | Evento recusado (409) | — | guardado com sincronizado = 2; evento seguinte entregue |
| Teste integrado com câmera | — | — | 6 de 6 eventos enviados da fila local à API (EXP-003, modelo v1) |

## 6.5 Dashboard (Tabela 6 do TCI)

**Tabela R11 — Requisitos de interface.** Fonte: `dashboard/` (PR #9), `api/main.py`.

| Visão | Critério | Situação |
|---|---|---|
| Painel de alertas | Atualização automática (polling) | Implementado: polling a cada 3 s |
| Métricas consolidadas | Barras por motorista e faixa horária | Implementado: gráficos por hora e por motorista (`por_motorista` de `/metricas/resumo`) |
| Status da frota | Geolocalização e veículos ativos | Implementado: tabela de `GET /api/v1/frota` (veículo, viagem, motorista, último evento) e mapa OpenStreetMap com a última posição do GPS recebida com um evento (testado com evento de teste em banco temporário, 08/10/2026). GPS físico: pendente de teste |

## 6.6 Execução dos casos de teste (seção 4 do TCI)

**Tabela R12 — CT01 a CT14.**

| CT | Cenário | Resultado esperado | Execução | Resultado |
|---|---|---|---|---|
| CT01 | Motorista atento | Não emitir alerta | `test_events.py` | Estado 0 |
| CT02 | Piscada natural | Não emitir alerta | `test_events.py` | Estado 0 abaixo de 0,3 s |
| CT03 | Olhos fechados acima do limite | Alerta sonoro e visual | `test_events.py` | Estados 1 / 2 / 3 em 0,3 / 1,5 / 4,0 s |
| CT04 | Retorno ao estado atento | Interromper alerta | `test_events.py` | Estado 0 ao abrir os olhos |
| CT05 | Envio via API | Registrar e enviar evento | `api/test_api.py` | 201 e evento recuperado |
| CT06 | Falha de comunicação | Manter local e armazenar | `api/test_persistencia.py` | Evento guardado e reenviado |
| CT07 | Óculos | Manter detecção | — | Não executado |
| CT08 | Baixa iluminação | Degradação mínima | — | Não executado |
| CT09 | Bocejo | Registrar possível fadiga | `verify_app.py` (DMD) | Recall 0,669; precisão 0,882 (R6) |
| CT10 | Cabeça inclinada | Detectar sonolência | — | Não executado (classe não treinada) |
| CT11 | Persistência | Evento no banco | `api/test_persistencia.py` | GET 200 após reiniciar a API |
| CT12 | Funcionamento offline | Alertas locais continuam | `api/test_persistencia.py` + arquitetura | Inferência e alerta locais; API fora não bloqueia (fila em thread separada) |
| CT13 | Fechamento rápido dos olhos | Não classificar como fadiga | `test_events.py` | Estado 0 abaixo de 0,3 s |
| CT14 | Tempo de resposta | Alerta no intervalo esperado | `latencia_alerta.py` | **Pendente** |

CT01–CT04 e CT13 testam a regra de estados em software; a execução com câmera e placa (prints para o apêndice) segue `docs/checklist_video.md`.
