# Instruções para assistentes de IA (Claude, GPT, Codex e outros)

TCC de detecção de sonolência em motoristas — **vertente SmartCity**. Webcam → YOLOv8n no notebook (`main.py`, `detector.py`, `events.py`) → ESP32 por USB-serial (`hardware.py`, `firmware/esp32_alert/`) → fila SQLite `edge.db` → API FastAPI + PostgreSQL (`api/`) → dashboard React (`dashboard/`). Treino e avaliação em `training/`.

O estado do projeto, as decisões (DEC-xxx) e os experimentos (EXP-xxx) estão em `CONTEXTO_MESTRE_TCC.md`. Leia as partes relevantes antes de propor mudanças, e não altere uma decisão registrada sem dizer qual é a decisão atual, o problema e a nova proposta.

## Declaração de uso de IA (regra do curso — obrigatória)

- **Permitido:** código e testes; execução de scripts e organização de dados brutos em tabelas; revisão linguística e de forma **sem mudar o conteúdo**; sugerir termos de busca bibliográfica.
- **Proibido:** escrever ou sugerir texto de Análise dos Resultados, Conclusões, Recomendações ou discussão crítica; interpretar os dados empíricos; criar, completar ou "corrigir de memória" referências bibliográficas. No máximo, apontar que uma referência não confere com a fonte, para o grupo verificar.
- Se um pedido cruzar essa linha, avise e não faça.
- Todo uso de IA é registrado por quem usou em `docs/registro_ia.md` (data, ferramenta, versão do modelo, arquivos e finalidade). Quem usa ChatGPT ou outra ferramenta registra também.

## Dados, imagens e privacidade

- **Nunca abrir, descrever ou enviar a uma IA imagens ou vídeos com rostos:** `data/`, `~/Documents/tcc/dmd`, `*_batch*.jpg` das pastas `kaggle_v*`, capturas próprias. Ler nomes de arquivo, anotações JSON e métricas é permitido.
- Não versionar frames, vídeos ou rótulos: a licença do DMD (CC BY-NC-ND 4.0) não permite redistribuir.
- Não abrir arquivos pessoais fora do projeto sem perguntar antes.

## Números e resultados

- Todo número citado vem de um EXP do `CONTEXTO_MESTRE_TCC.md` ou de arquivo de resultado (`runs/*.json`, `latencia_*.json`, `metricas.json` do Kaggle). Nunca inventar, estimar ou arredondar para "ficar bonito".
- Resultado novo vira um EXP no contexto mestre: data, máquina e sistema, comando exato, valores brutos, limites e arquivo de origem.
- Tabelas prontas para o TC II: `docs/resultados_tc2.md` (só números, sem discussão).

## Ambiente e comandos

- `.venv` (Python 3.14): app, API, treino e avaliação com Ultralytics.
- `.venv-mp` (Python 3.12, MediaPipe 0.10.21): só `training/prepare_*.py` e `training/baseline_ear_mar.py`; o MediaPipe 1.0.1 aborta no macOS.
- Testes (rodar antes de qualquer PR):
  `python test_events.py` · `python api/test_api.py` · `python api/test_persistencia.py` · `python firmware/esp32_alert/test_gps.py` · `cd dashboard && npm run build`
- Os testes da API usam o banco `drowsiness_test`. **Não** usar o banco `drowsiness` para testes e **não** rodar `api/seed.py` (dados sintéticos) antes de demonstração ou coleta de resultados.
- Firmware: `mpremote cp firmware/esp32_alert/gps.py :gps.py + cp firmware/esp32_alert/main.py :main.py`.
- Hardware e bancada: `docs/hardware.md`. Guia do usuário: `docs/guia_usuario.md`. Contrato da API: `docs/api_contract.md`.

## Código e Git

- Mudanças pequenas, no estilo do código ao redor; sem dependência nova sem necessidade.
- Branch nova a partir da `main`, Conventional Commits em inglês e PR para a `main`.
