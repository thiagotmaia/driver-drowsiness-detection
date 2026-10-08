# Rascunho — Declaração de Uso de Ferramentas de IA Generativa

Base: modelo do professor (`DECLARACAO DE IA.docx`) e `docs/registro_ia.md`. Preencher os `____`, conferir cada linha e passar para o .docx. **Todos os autores assinam; o orientador assina o "ciente".** CPF e RA ficam só no documento assinado, não no repositório.

## 1. Identificação

- Título do trabalho: ____
- Autores (nome completo, CPF, RA): ____
- Curso / instituição: ____
- Orientador: ____

## 2. Natureza do uso

(X) Houve utilização de ferramentas de IA generativa, detalhada no Quadro 1.

## Quadro 1 — Matriz de emprego técnico de IA

| Ferramenta e desenvolvedor | Versão / checkpoint | Ambiente de acesso | Período | Seção do trabalho / artefato | Finalidade específica | Intervenção humana pós-geração (%) |
|---|---|---|---|---|---|---|
| Claude Code (Anthropic) | `claude-sonnet-5` | App desktop (Claude Code) | 08/09/2026 a 21/09/2026 | Código do protótipo (`main.py`, `detector.py`, `hardware.py`, `alert.py`, `config.py`), firmware ESP32 | Geração e refatoração de código Python/MicroPython; auditoria de consistência entre TCI e código | ____ |
| Claude Code (Anthropic) | `claude-sonnet-5-5` | App desktop (Claude Code) | 06/10/2026 a 07/10/2026 | Pipeline de treino (`training/`), API e banco (`api/`) | Scripts de preparação de dados, treino e avaliação; API FastAPI/PostgreSQL e testes | ____ |
| Claude Code (Anthropic) | `claude-sonnet-5-5` | ____ | 07/10/2026 | Dashboard (`dashboard/`) — Kauã | Código do dashboard React e exportação para Excel | ____ |
| Claude Code (Anthropic) | `claude-opus-5-5` | App desktop (Claude Code) | 08/10/2026 | Fila offline e regra de estados (`events.py`), GPS e latência do alerta (`hardware.py`, `firmware/`), `api/`, scripts de avaliação (`training/verify_app.py`, `training/baseline_ear_mar.py`); Seção 6 (tabelas) e Guia do Usuário (rascunho) | Código e testes; execução de scripts e organização tabular de dados brutos (sem interpretação); rascunho de documentação técnica | ____ |
| ____ (Arthur) | ____ | ____ | ____ | ____ | ____ | ____ |
| ChatGPT (OpenAI)? | ____ | ____ | ____ | Bibliografia? | Prospecção bibliográfica (mapeamento de termos de busca)? — **confirmar** | ____ |

Não usado em nenhuma ferramenta: redação da Análise dos Resultados, Conclusões, Recomendações, revisão teórica, interpretação dos dados e criação de referências.

Técnicas de refinamento (eixo 3 do modelo): ____ (ex.: contexto do repositório e do arquivo `CONTEXTO_MESTRE_TCC.md` fornecido à ferramenta; sem RAG externo, sem few-shot formal).

## 3. Protocolo de auditoria e prompts

- Conversas do Claude Code exportadas e guardadas fora do repositório em: `~/Documents/tcc/registro_ia/` (uma por sessão/dia; a de 08/10 foi exportada parcialmente, reexportar ao fim do dia). Sessões anteriores (08/09 a 07/10): ____
- Histórico do ChatGPT (se usado) exportado em: ____
- Prazo de guarda: 5 anos.

## 4. Pontos a conferir antes de assinar

- [ ] Toda referência e todo número do texto conferidos na fonte primária (artigos, `metricas.json`, `results.csv`, JSONs em `runs/`).
- [ ] Nenhum dado pessoal ou sensível enviado a ferramentas de IA: imagens com rostos (DMD, capturas próprias) não foram abertas nem enviadas; só nomes de arquivos, anotações JSON e métricas.
- [ ] **Atenção (08/10/2026):** ao procurar a declaração de IA nos Downloads, a ferramenta abriu um PDF de declaração de vínculo de emprego (Clicksign) que contém CPF e matrícula de um autor e o CPF de uma funcionária de RH. Não é dado da pesquisa, mas é dado pessoal que passou pela ferramenta e está na transcrição exportada. Decidir com o grupo como declarar (ex.: registrar o incidente no Quadro 1/protocolo e guardar a transcrição com acesso restrito).
- [ ] IA não listada como autora ou coautora em nenhum lugar do trabalho.
- [ ] Texto do TC II coerente com este quadro (o que está declarado aqui é o que aconteceu).
