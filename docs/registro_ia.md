# Registro de uso de IA

Base para o Quadro 1 da Declaração de Uso de IA. Cada integrante registra o próprio uso **no mesmo dia**. Prompts e respostas brutas ficam guardados fora do repositório.

Colunas: data, quem, ferramenta e desenvolvedor, versão do modelo, onde entrou (arquivo ou seção), finalidade, intervenção humana (o que você revisou, testou ou reescreveu).

| Data | Quem | Ferramenta | Versão | Onde entrou | Finalidade | Intervenção humana |
|---|---|---|---|---|---|---|
| 08/09/2026 a hoje | Thiago | Claude Code, app desktop (Anthropic) | `claude-sonnet-5` (08/09 a 21/09); `claude-sonnet-5-5` (06/10 a 07/10) | `hardware.py`, `main.py`, `config.py`, `detector.py`, `alert.py`, `firmware/esp32_alert/`, `training/`, `docs/`, `CONTEXTO_MESTRE_TCC.md` | Código, adaptação do firmware, pipeline de treino, auditoria de consistência entre TCI e código, rascunho de documentação técnica | **a preencher** (o que foi executado, testado e reescrito por você) |
| 07/10/2026 | Kauã | Claude Code (Anthropic) | `claude-sonnet-5-5` | `dashboard/` (pasta inteira) | Código do dashboard React que consome a API, incluindo exportação para Excel | **a preencher** (o que foi executado, testado e entendido) |
| 08/10/2026 | Thiago | Claude Code, app desktop (Anthropic) | `claude-opus-5-5` | `events.py` (tabela `Local_EventoFadiga`, rejeição 4xx, regra de estados), `hardware.py` e `firmware/esp32_alert/` (GPS NEO-6M, latência do alerta), `api/` (localização, `/api/v1/frota`, testes de persistência), `latencia_alerta.py`, `training/verify_app.py`, `training/baseline_ear_mar.py`, `docs/guia_usuario.md`, `docs/checklist_video.md`, `docs/resultados_tc2.md`, `docs/api_contract.md`, `CONTEXTO_MESTRE_TCC.md` (registro bruto do EXP-006 ao EXP-008, DEC-013) | Código e testes; execução de scripts de avaliação e organização tabular dos números brutos; rascunho de documentação técnica (guia, checklist, tabelas da seção 6 sem análise); leitura de 2 artigos sobre bocejo para decisão de implementação (não usada no texto) | **a preencher** |
| ____ | Arthur | ____ | ____ | ____ | ____ | **a preencher** (se não usou IA, registrar "não usou") |
| ____ | ____ | ChatGPT (OpenAI)? | ____ | busca bibliográfica? | Confirmar: um link enviado em 08/10 tinha `utm_source=chatgpt.com` | **a preencher** |
