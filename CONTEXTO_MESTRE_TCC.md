# TCC — Sistema Inteligente de Detecção de Sonolência e Fadiga

> **Documento mestre de contexto do projeto**
>
> Este arquivo é a fonte principal de contexto para desenvolvimento, arquitetura, documentação e discussões relacionadas ao TCC.
>
> **Regra:** antes de propor alterações técnicas ou continuar o desenvolvimento, leia este documento. Ao final de decisões relevantes, atualize as seções correspondentes.
>
> **Última atualização:** 06/10/2026

---

# 1. Objetivo do projeto

Desenvolver um sistema capaz de identificar sinais de **sonolência, fadiga e perda de atenção do motorista em tempo real**, utilizando visão computacional e inteligência artificial.

O sistema deverá analisar o motorista por meio de uma câmera e identificar comportamentos relevantes, como:

* fechamento prolongado dos olhos;
* microsono;
* frequência/duração do fechamento ocular;
* bocejos;
* possível diferenciação entre bocejo e fala;
* desvio de atenção;
* posição/orientação da cabeça;
* outros indicadores de fadiga que sejam tecnicamente justificáveis.

Quando uma situação de risco for identificada, o sistema deverá gerar um alerta.

Além da detecção local, os eventos poderão ser enviados para uma API e armazenados para posterior análise.

---

# 2. Escopo conceitual

O projeto possui quatro grandes componentes:

```text
CAPTURA
   ↓
VISÃO COMPUTACIONAL / IA
   ↓
MOTOR DE DECISÃO
   ↓
┌─────────────────┬──────────────────┐
│                 │                  │
ALERTA          API/BD            DASHBOARD
│
↓
ESP32 / hardware
```

O sistema não deve ser tratado apenas como "um YOLO detectando olhos".

A proposta é construir um **pipeline de monitoramento de fadiga**, no qual diferentes sinais são interpretados ao longo do tempo para determinar o nível de risco.

---

# 3. Arquitetura atual

## 3.1 Captura

Na primeira versão, será utilizada:

**câmera integrada do notebook**

A câmera será acessada pela aplicação utilizando OpenCV.

Exemplo conceitual:

```python
camera = cv2.VideoCapture(0)
```

Não é necessário comprar webcam externa inicialmente.

---

## 3.2 Processamento

O processamento principal será executado no:

**notebook/computador**

O ESP32 NÃO será responsável por executar o modelo principal de visão computacional.

Pipeline previsto:

```text
Câmera
   ↓
OpenCV
   ↓
Detecção / YOLO
   ↓
Landmarks / características faciais
   ↓
Análise temporal
   ↓
Motor de decisão
   ↓
Nível de fadiga
```

---

# 4. Tecnologias previstas

## Visão computacional

* Python
* OpenCV
* YOLO
* MediaPipe e/ou solução equivalente para landmarks faciais

A utilização definitiva de cada tecnologia deverá ser validada experimentalmente.

Não adicionar bibliotecas apenas por conveniência.

Toda dependência deve possuir função clara dentro da arquitetura.

---

## Machine Learning / IA

YOLO poderá ser utilizado para detecção/classificação dos estados relevantes.

Exemplos:

```text
olho_aberto
olho_fechado
bocejo
```

Entretanto, YOLO não necessariamente será responsável por toda a lógica de fadiga.

Landmarks faciais e algoritmos temporais poderão complementar a detecção.

---

## Backend

Tecnologia definitiva ainda deverá ser validada.

Responsabilidades previstas:

* receber eventos;
* validar dados;
* persistir eventos;
* disponibilizar consultas;
* fornecer dados ao dashboard.

---

## Banco de dados

Banco inicialmente previsto:

**PostgreSQL**

Deverá armazenar eventos relevantes, e não necessariamente cada frame processado.

---

## Hardware

Hardware adquirido:

**ESP32 DevKit / ESP32 ESP-32S — kit de desenvolvimento**

O ESP32 será utilizado inicialmente como **atuador/controlador IoT**, e não como processador do YOLO.

Possíveis componentes:

* LEDs;
* buzzer;
* motor vibratório;
* display OLED;
* outros dispositivos de alerta.

---

# 5. Arquitetura ESP32

Fluxo inicial:

```text
NOTEBOOK

Câmera integrada
       ↓
OpenCV
       ↓
YOLO / landmarks
       ↓
Motor de decisão
       ↓
NORMAL / ATENÇÃO / PERIGO
       ↓
Comunicação serial USB
       ↓

ESP32

       ↓
┌──────────┬───────────┬─────────────┐
│          │           │             │
LED      BUZZER     VIBRAÇÃO      DISPLAY
```

Inicialmente, a comunicação poderá ser realizada via:

**USB + Serial**

Exemplo conceitual:

```text
NORMAL
FADIGA
PERIGO
```

Posteriormente poderá ser avaliada comunicação por Wi-Fi.

---

# 6. ESP32-CAM

Foi discutida a possibilidade de utilização futura de uma ESP32-CAM.

Ela NÃO é necessária para o primeiro MVP.

A arquitetura atual utilizará a câmera do notebook.

Caso seja adicionada posteriormente:

```text
ESP32-CAM
     ↓
captura/transmissão
     ↓
Notebook / Edge Device
     ↓
IA
     ↓
ESP32
     ↓
alertas
```

O ESP32 atualmente adquirido continuará sendo útil para controle dos atuadores.

Não trocar o ESP32 DevKit por ESP32-CAM sem existir uma necessidade arquitetural comprovada.

---

# 7. Possível evolução para Edge AI

Uma versão futura poderá substituir o notebook por hardware dedicado.

Possibilidades a serem estudadas:

* Raspberry Pi;
* NVIDIA Jetson;
* mini PC;
* outro dispositivo Edge AI.

Arquitetura:

```text
Câmera
   ↓
Edge Device
   ↓
Modelo de IA
   ↓
Motor de decisão
   ↓
ESP32
   ↓
Alertas
```

Isso aproximaria o protótipo de uma implementação embarcada automotiva.

Não faz parte obrigatoriamente do MVP.

---

# 8. Estados de fadiga

Ainda deverão ser validados experimentalmente.

Modelo conceitual inicial:

### Nível 0 — Normal

Motorista atento.

Possível resposta:

```text
LED verde
```

### Nível 1 — Atenção

Primeiros sinais de fadiga.

Possíveis indicadores:

* piscadas prolongadas;
* aumento da frequência de fechamento ocular;
* bocejo;
* desvio de atenção.

Possível resposta:

```text
LED amarelo
```

### Nível 2 — Perigo

Indícios fortes de sonolência ou microsono.

Possível resposta:

```text
LED vermelho
BUZZER
VIBRAÇÃO
```

Os thresholds NÃO devem ser definidos arbitrariamente.

Devem possuir justificativa bibliográfica e/ou experimental.

---

# 9. Microsono

Requisito atualmente considerado:

**fechamento ocular > 1500 ms**

deverá ser tratado como possível evento crítico de microsono.

Meta de resposta após confirmação do evento:

**≤ 100 ms**

Esse requisito deverá ser validado durante os experimentos.

---

# 10. Requisitos de desempenho

Meta inicial do pipeline:

**FPS ≥ 30**

Consequentemente, temos como referência aproximada:

```text
1000 ms / 30 FPS ≈ 33,3 ms/frame
```

Meta:

**latência de processamento próxima ou inferior a 33 ms por frame**, quando aplicável à definição adotada de latência.

IMPORTANTE:

FPS e latência não são exatamente a mesma métrica.

Devem ser medidos separadamente no TCC.

---

# 11. Métricas do modelo

O trabalho não poderá afirmar que o modelo "funciona bem" apenas por observação visual.

Devem existir métricas quantitativas.

Para YOLO, considerar:

* Precision;
* Recall;
* F1-score;
* mAP@0.5;
* mAP@0.5:0.95;
* matriz de confusão.

Também deverão ser analisados:

* FPS;
* latência média;
* P95/P99 de latência, se relevante;
* consumo computacional;
* falsos positivos;
* falsos negativos.

---

# 12. Landmarks faciais

Caso sejam utilizados landmarks, a meta inicial considerada é:

**≥ 90% de desempenho/confiabilidade na condição de teste definida.**

Essa métrica precisa ser formalizada.

Não escrever simplesmente "90% de precisão dos landmarks" sem definir:

* o que está sendo medido;
* dataset;
* ground truth;
* condições de iluminação;
* distância;
* posição da cabeça.

---

# 13. Bocejo versus fala

Um desafio importante é evitar:

```text
motorista falando
        ↓
boca aberta
        ↓
falso bocejo
```

O algoritmo não deverá considerar simplesmente:

```text
boca aberta = bocejo
```

Devem ser considerados fatores temporais e/ou características adicionais.

Exemplos:

* duração;
* amplitude;
* sequência temporal;
* frequência;
* combinação com olhos e cabeça.

A solução definitiva deverá ser determinada experimentalmente.

---

# 14. Desvio de atenção

O sistema poderá detectar quando o motorista permanece olhando para fora da região considerada segura.

Possíveis sinais:

* rotação da cabeça;
* landmarks;
* orientação facial;
* direção aproximada do olhar.

Não confundir movimentos rápidos e naturais com distração.

Será necessário considerar duração temporal.

---

# 15. Motor de decisão

O nível de fadiga NÃO deverá depender obrigatoriamente de uma única detecção.

Exemplo conceitual:

```text
olhos fechados
+
tempo
+
bocejos
+
orientação da cabeça
+
histórico recente
        ↓
MOTOR DE DECISÃO
        ↓
nível de fadiga
```

Esse componente deverá possuir regras claras, testáveis e documentadas.

Evitar uma sequência extensa de `if/else` sem modelagem ou justificativa.

---

# 16. API

Endpoints inicialmente definidos:

```http
POST /api/v1/eventos
```

Resposta esperada:

```http
201 Created
```

Consulta individual:

```http
GET /api/v1/eventos/{id}
```

Resposta esperada:

```http
200 OK
```

A API deverá utilizar versionamento.

Outros endpoints poderão ser adicionados conforme os requisitos do dashboard forem definidos.

---

# 17. Eventos

Exemplo conceitual de evento:

```json
{
  "tipo": "MICROSONO",
  "nivel": "PERIGO",
  "duracaoMs": 1830,
  "confianca": 0.94,
  "timestamp": "..."
}
```

O schema definitivo ainda deverá ser definido.

Evitar armazenar informações sem utilidade analítica.

---

# 18. Dashboard

O painel deverá permitir visualizar informações como:

* alertas;
* eventos de fadiga;
* quantidade por período;
* motorista;
* horário;
* nível de risco;
* status da frota, caso esse conceito permaneça no escopo.

O dashboard deve responder perguntas úteis, não existir apenas como elemento visual.

---

# 19. Banco de dados e desempenho

Deverão ser avaliados:

* modelagem;
* índices;
* volume de eventos;
* consultas utilizadas pelo dashboard;
* paginação;
* retenção de dados;
* concorrência;
* testes de carga.

Evitar:

* `SELECT *` desnecessário;
* consultas N+1;
* ausência de índices em filtros recorrentes;
* armazenar frames continuamente sem justificativa;
* polling excessivo.

---

# 20. Segurança

Mesmo sendo um TCC, aplicar práticas reais de engenharia.

Considerar:

* validação de entrada;
* autenticação/autorização caso necessária;
* secrets fora do código;
* `.env`;
* `.gitignore`;
* sanitização;
* tratamento de erros;
* logging;
* CORS restritivo quando aplicável;
* dependências atualizadas;
* princípio do menor privilégio.

Nunca colocar no Git:

```text
senhas
tokens
connection strings
API keys
```

---

# 21. Privacidade

O projeto processa imagens de pessoas.

Portanto, privacidade deve ser considerada desde a arquitetura.

Preferência:

**processar vídeo localmente e transmitir somente eventos.**

Exemplo:

```text
ERRADO/EVITAR

Vídeo contínuo
    ↓
Servidor


PREFERÍVEL

Vídeo
 ↓
processamento local
 ↓
evento
 ↓
API
```

Armazenamento de imagens deverá existir apenas se houver justificativa acadêmica/técnica.

---

# 22. Organização de código

O projeto deve evitar estrutura de "vibe coding".

Princípios:

* separação de responsabilidades;
* módulos pequenos;
* nomes claros;
* configuração externa;
* tipagem quando possível;
* tratamento consistente de erros;
* logging estruturado;
* testes;
* documentação das decisões arquiteturais.

Não criar abstrações desnecessárias apenas para parecer sofisticado.

---

# 23. Princípios de desenvolvimento

Toda implementação deve responder:

1. Qual problema resolve?
2. Por que essa tecnologia foi escolhida?
3. Existe alternativa mais simples?
4. Como será testada?
5. Como será medida?
6. Qual impacto no desempenho?
7. Qual impacto na arquitetura?
8. Existe referência científica/técnica para a decisão?

---

# 24. Regra contra código gerado sem critério

Código produzido com auxílio de IA deve ser tratado como código não revisado.

Antes de incorporar:

* entender;
* revisar;
* executar;
* testar;
* medir;
* refatorar quando necessário.

Nunca inserir código no projeto apenas porque "funcionou".

Deve ser possível explicar o funcionamento durante a banca.

---

# 25. Evidência científica

Afirmações importantes deverão possuir referências.

Principalmente:

* definição de fadiga;
* definição de microsono;
* EAR;
* PERCLOS;
* duração de piscadas;
* características de bocejo;
* relação entre sinais faciais e sonolência;
* métricas de visão computacional;
* Edge AI;
* desempenho do YOLO.

Preferir:

1. artigos científicos;
2. IEEE;
3. ACM;
4. Springer;
5. ScienceDirect;
6. documentação oficial;
7. trabalhos acadêmicos relevantes.

Blogs deverão ser usados apenas como material complementar.

---

# 26. Feedback acadêmico já recebido

Um ponto crítico identificado anteriormente é a necessidade de apresentar **resultados empíricos**.

O trabalho precisa demonstrar resultados mensuráveis relacionados a:

* desempenho do YOLO;
* métricas do modelo;
* latência;
* Edge AI;
* testes;
* desempenho do banco/API.

Não deixar avaliação experimental somente para o final do projeto.

---

# 27. Estratégia de experimentação

Cada evolução importante deverá produzir evidência.

Exemplo:

```text
Experimento 01
Modelo: YOLO ...
Hardware: ...
Dataset: ...
Resolução: ...
Frames analisados: ...
FPS médio: ...
Latência média: ...
mAP@0.5: ...
Precision: ...
Recall: ...
Conclusão: ...
```

Manter histórico dos experimentos.

Isso facilitará enormemente a escrita do TCC.

---

# 28. MVP 1

Primeiro objetivo funcional:

```text
Câmera do notebook
        ↓
detecção simples
        ↓
identificar olhos fechados
        ↓
medir duração
        ↓
classificar situação
        ↓
enviar comando Serial
        ↓
ESP32
        ↓
acionar LED/buzzer
```

O objetivo do MVP não é atingir imediatamente toda a precisão final.

É validar o pipeline ponta a ponta.

---

# 29. MVP 2

Adicionar:

* landmarks;
* melhor análise ocular;
* bocejo;
* análise temporal;
* níveis de fadiga.

---

# 30. MVP 3

Adicionar:

* API;
* PostgreSQL;
* persistência de eventos;
* dashboard;
* métricas.

---

# 31. MVP 4

Otimização e avaliação:

* benchmark;
* FPS;
* latência;
* precisão;
* recall;
* mAP;
* testes de carga;
* análise de falsos positivos;
* análise de falsos negativos.

---

# 32. Roadmap conceitual

```text
[1] Webcam funcionando
        ↓
[2] Detecção facial
        ↓
[3] Olhos
        ↓
[4] Tempo de fechamento
        ↓
[5] ESP32
        ↓
[6] Buzzer/LED
        ↓
[7] Bocejo
        ↓
[8] Atenção/cabeça
        ↓
[9] Motor de fadiga
        ↓
[10] API
        ↓
[11] PostgreSQL
        ↓
[12] Dashboard
        ↓
[13] Testes
        ↓
[14] Benchmark
        ↓
[15] Resultados acadêmicos
```

---

# 33. Decisões tomadas

## DEC-001 — Câmera inicial

**Decisão:** utilizar câmera integrada do notebook.

**Motivo:** reduz complexidade e custo e permite desenvolver a visão computacional diretamente no ambiente onde o modelo será executado.

---

## DEC-002 — ESP32

**Decisão:** utilizar ESP32 DevKit.

**Responsabilidade:** atuação física/IoT.

Não executar inicialmente o modelo principal de visão computacional nele.

---

## DEC-003 — ESP32-CAM

**Decisão atual:** não comprar/substituir o ESP32 DevKit por ESP32-CAM neste momento.

Pode ser adicionada futuramente caso exista necessidade de câmera remota/embarcada.

---

## DEC-004 — Processamento

**Decisão:** processamento inicial no notebook.

Uma implementação Edge dedicada poderá ser estudada posteriormente.

---

## DEC-005 — Comunicação ESP32

**Decisão inicial:** comunicação Serial via USB.

Wi-Fi poderá ser implementado posteriormente.

---

## DEC-006 — Protocolo Serial Python → ESP32

**Decisão:** protocolo de 1 caractere + newline (`"0"`, `"1"`, `"2"`, `"3"`), representando
os 4 níveis já usados no firmware do Arthur (Atento / Fadiga leve / Fadiga grave / Dormindo).

**Motivo:** reaproveita o firmware já validado no Wokwi sem redesenhar a lógica de estados;
simples de depurar manualmente digitando no Serial Monitor.

**Mapeamento de tempo → estado (`main.py` / `config.py`):**

```text
olhos abertos                          -> 0 (Atento)
olhos fechados < 0.3s                  -> 0 (piscada natural, ignorada)
olhos fechados 0.3s - 1.5s             -> 1 (Fadiga leve)
olhos fechados 1.5s - 4s               -> 2 (Fadiga grave)   [1.5s = limiar de microssono do TCI]
olhos fechados >= 4s                   -> 3 (Dormindo)       [4s = ALERT_TIME, também dispara o alarme sonoro]
```

Esses cortes ainda não têm validação experimental — são um ponto de partida a ajustar
quando houver testes com o hardware físico e/ou dados reais de fechamento ocular.

**Consequências:** `hardware.py` (novo módulo) abre a porta serial e cai em modo dry-run
(loga o comando, não trava a aplicação) se o ESP32 não estiver conectado — permite
desenvolver a lógica de decisão sem depender da placa física estar montada.

---

## DEC-007 — (REVOGADA pela DEC-008) Redução de escopo do modelo de IA (adiar bocejo e inclinação de cabeça)

**Problema:** o `best.pt` atual (ver EXP-000) só detecta olho aberto/fechado. O TCI descreve
bocejo e inclinação de cabeça como parte do modelo (RF09/RF11/RF12, dependendo da seção),
mas isso exigiria montar um dataset novo (NTHU-DDD + YawDD ou equivalente), anotar e retreinar
— trabalho de escopo considerável frente ao cronograma até outubro.

**Alternativas:** (a) manter só detecção ocular agora e tratar bocejo/cabeça como evolução
futura; (b) iniciar imediatamente a coleta/anotação do dataset completo, mesmo que atrase
ESP32 e a coleta de métricas reais.

**Decisão:** opção (a). O MVP atual permanece com detecção binária de olhos. Bocejo e
inclinação de cabeça ficam fora do escopo desta fase.

**Justificativa:** priorizar fechar o pipeline ponta a ponta (câmera → detecção → ESP32) e
produzir métricas experimentais reais (Precision/Recall/F1/mAP/FPS/latência) sobre o que já
existe — item que a seção 26 já registra como feedback crítico pendente da banca. Adicionar
classes novas sem esse fechamento aumentaria o risco de chegar à entrega sem nenhum resultado
quantitativo validado.

**Consequências:** RF09/RF11/RF12 (bocejo e inclinação de cabeça, conforme a matriz de
rastreabilidade do TCI) continuam como "não implementado" nesta fase — isso precisa ficar
explícito na próxima atualização do documento acadêmico, não escondido. O próximo passo de
ML não é coleta de dataset novo, e sim validar o modelo de olhos existente com métricas reais.

---

## DEC-008 — Fontes de dados para as 4 classes (revoga DEC-007)

**Decisão (06/10/2026):** o treino volta a seguir o TCI, com 4 classes (`olhos_abertos`, `olhos_fechados`, `bocejo`, `cabeca_inclinada`).

**Fontes:** DMD (Vicomtech), repositório Drowsiness só RGB, como fonte principal para olhos e bocejo, com anotações humanas; capturas próprias com consentimento para `cabeca_inclinada`; YawDD e NTHU-DDD como reserva. Detalhes e restrições de licença em `training/README.md`.

**Rótulos:** classe vem da anotação do DMD ou do protocolo de captura; a caixa vem de landmarks (MediaPipe). Divisão por participante.

**Observação:** no DMD todo frame "fechado" está dentro de uma anotação de piscada, então a regra usa apenas o estado do olho. DEC-007 fica revogada.

---

## DEC-009 — Evento de bocejo (sem escalonamento por contagem)

**Decisão (07/10/2026):** bocejo contínuo por pelo menos `YAWN_MIN_TIME` (1,0 s, valor inicial não validado) gera um evento `FADIGA_BOCEJO`, nível `baixo`, sem alarme e sem acionar o ESP32. Não há regra de "x bocejos em y minutos" no app.

**Justificativa:** não existe um valor único na literatura consultada. As regras achadas divergem entre si: 1 bocejo/min = fadiga inicial e mais de 1/min = fadiga (estudo de classificação por frequência, autoria a confirmar); ~3 bocejos em 30 s (patente dos EUA, não é evidência científica); 2 a 3 bocejos em 3 min (projeto comercial). Adotar uma delas exige fonte primária conferida pelo grupo e declaração de que não foi validada no nosso conjunto (bocejos encenados).

**Pistas de leitura (conteúdo NÃO verificado; só resumos de busca):** SAE 2012-01-0737 "Early Detection of Reduced Alertness using Subsidiary Behavior"; arXiv 2208.14694 "Modelling and Detection of Driver's Fatigue using Ontology"; Karger "Interplay between Yawning and Vigilance: A Review".

**Uso no dashboard:** contagem de bocejos por hora (a API já agrega por tipo e por hora), sem afirmar que indica sono.

**Limite:** o modelo foi treinado só com bocejos sem a mão e nunca viu fala; falso positivo ao falar não testado (cenário C4 do TCI).

---

## DEC-010 — Sem acesso ao professor: seguir o TCI como está

**Decisão (07/10/2026):** as perguntas ao professor (hipóteses H1/H2/H4, backend, autorização curta, pesos treinados) ficam sem resposta. O trabalho segue o que está escrito no TCI.

**Consequência:** as hipóteses H1 a H4 permanecem como no TCI e precisam ser avaliadas ou declaradas não avaliadas na Análise. H1, H2 e H4 comparam YOLO com EAR/MAR; sem uma linha de base EAR/MAR implementada não há como avaliá-las com dados. O TCI (3.3) também promete "comparação com abordagens tradicionais".

**Cabeça inclinada:** além das gravações de Thiago e Kauã, buscar outra fonte (candidatas: frames do próprio DMD com inclinação ≥ 15° medida por landmarks, AFLW2000-3D).

---

## DEC-011 — Implementar o que o TCI promete (07/10/2026)

**Decisão do grupo:** tudo que está escrito no TCI será implementado, em vez de ajustar o texto: PostgreSQL no servidor (com o modelo completo Motorista, Veículo, Dispositivo, Viagem, EventoFadiga, Alerta; SQLite local no edge), YawDD como base adicional (o NTHU-DDD foi retirado em 07/10/2026: DMD é a fonte principal, sem pedir a licença), linha de base EAR/MAR para as hipóteses, os 14 casos de teste (CT01 a CT14) e os 6 cenários (C1 a C6), dashboard com polling ou WebSocket.

**Regra de divisão de dados do TCI (3.1):** 70% treino, 20% validação, 10% teste. O TCI não define percentual por base. Situação atual (DMD): 65,6% / 28,2% / 6,2% das imagens (9.087 / 3.903 / 856); por participante 9 / 3 / 1 de 13. Ajustar a divisão por participante para se aproximar de 70/20/10 sobre o conjunto combinado.

**Risco declarado:** escopo grande para 3 dias; priorizar primeiro os itens eliminatórios da qualificação (vertente, prova de hardware, métricas de IA, vídeo com todos, guia reproduzível, declaração de IA).

---

## DEC-012 — API migrada para PostgreSQL com o modelo do TCI (07/10/2026)

**Decisão/implementação:** a API passou de SQLite para PostgreSQL 16 (Homebrew, banco `drowsiness`), com as 6 tabelas do dicionário do TCI (motorista, veiculo, dispositivo, viagem, evento_fadiga, alerta). Regras: o `id_dispositivo` do payload é o `numero_serie` de um dispositivo ativo (404 se não); todo evento pertence a uma viagem ativa do veículo (RN05, 409 se não); alerta emitido gera linha em `alerta`; `enviado_api` e `data_envio_api` registrados. Cadastros (motorista, veículo, dispositivo, viagem) são de exemplo, fictícios (`api/seed_base.sql`). Colunas extras em `evento_fadiga`: `duracao_ms`, `fps_operacional`, `latencia_inferencia_ms`.

**Teste:** `python api/test_api.py` (banco separado `drowsiness_test`) valida contrato, RN05, alerta, UNIQUE/FK, métricas e CORS. Fumaça fim a fim com o `EventSender` do app: evento chegou ao PostgreSQL.

**Atualização (08/10/2026):** `edge.db` passou a usar a tabela `Local_EventoFadiga` do TCI (+ coluna `payload` com o JSON completo; `id_viagem` NULL, a API resolve a viagem; fila antiga `eventos_locais` migrada automaticamente). Teste da Tabela 5 com uvicorn e PostgreSQL reais: `api/test_persistencia.py` (API fora → evento guardado → API volta → 201 → API reinicia → GET 200), passou. Latência do alerta (Tabela 3) instrumentada no app: `config.ALERT_LATENCY_LOG` + `latencia_alerta.py` (frame → resposta do ESP32), ainda não executada com a placa.

**Pendente:** docker-compose.yml existe só como alternativa documentada (não testado, Docker Desktop ausente).

---

## DEC-013 — YawDD fora da avaliação (08/10/2026)

**Contexto:** a DEC-011 previa o YawDD como base adicional. Em 08/10 ele foi reavaliado só como conjunto de **avaliação externa** (sem retreino): C4 bocejo × fala (vídeos Mirror `Talking`/`Yawning`) e C3 óculos (`NoGlasses`/`Glasses`/`SunGlasses`), para YOLO e MAR.

**Decisão:** o grupo não conseguiu baixar o arquivo no IEEE DataPort dentro do prazo; o YawDD fica fora do TC II. Não é requisito eliminatório.

**Consequências para o texto:** (1) Metodologia: dizer que o YawDD, previsto no TCI, não foi usado, e que toda a avaliação do modelo é no DMD (treino e teste na mesma base; teste com 2 participantes). (2) Resultados: C3/CT07 (óculos) e C4 (bocejo × fala) como **não executados**; C2/CT08 (baixa iluminação) idem, salvo gravação própria. (3) Recomendações: validação externa em outra base (YawDD) como trabalho futuro.

---

# 34. Hardware atual

## Adquirido

* ESP32 DevKit / ESP32 ESP-32S;
* kit de prototipagem associado.

## Já disponível

* notebook;
* câmera integrada do notebook.

## Possíveis aquisições futuras

* buzzer ativo;
* LEDs adicionais;
* resistores;
* motor vibratório;
* transistor/MOSFET adequado para acionamento;
* diodo de proteção quando necessário;
* display OLED;
* fonte externa, caso necessária.

Não ligar cargas de corrente elevada diretamente aos GPIOs do ESP32.

---

# 35. Pendências técnicas atuais

* [ ] Receber ESP32.
* [ ] Identificar modelo exato da placa.
* [ ] Configurar ambiente de desenvolvimento.
* [ ] Testar upload de firmware.
* [ ] Fazer Blink.
* [ ] Testar comunicação Serial.
* [ ] Acessar câmera do notebook pelo OpenCV.
* [ ] Criar primeira detecção.
* [ ] Integrar Python → ESP32.
* [ ] Acionar LED pelo resultado da detecção.
* [ ] Adicionar buzzer.
* [ ] Definir dataset.
* [ ] Definir estratégia YOLO.
* [ ] Definir estratégia de landmarks.
* [ ] Formalizar algoritmo de fadiga.
* [ ] Definir arquitetura do backend.
* [ ] Definir schema do PostgreSQL.
* [ ] Definir dashboard.
* [ ] Criar metodologia de benchmark.

---

# 36. Questões em aberto

Ainda precisamos responder:

### IA

Qual versão/modelo YOLO oferece melhor equilíbrio entre precisão e FPS?

### Dataset

Usaremos dataset público, dataset próprio ou combinação?

### Landmarks

MediaPipe será suficiente ou outra solução será necessária?

### Bocejo

Qual estratégia permitirá diferenciar fala de bocejo?

### PERCLOS

Será utilizado?

### Motor de fadiga

Será baseado em regras, score ponderado ou outra estratégia?

### Backend

Qual framework será utilizado?

### Frontend

Qual tecnologia será utilizada no dashboard?

### Edge

Será necessário demonstrar execução fora do notebook?

---

# 37. Registro de experimentos

Manter esta estrutura:

## EXP-000 — Origem real do `best.pt` atual (auditoria)

**Data:** 08/09/2026

**Objetivo:** Determinar a origem real do modelo `best.pt` já commitado no repositório, já que nenhum notebook, script de treino ou documentação de dataset existe no projeto.

**Configuração:** Inspeção direta do checkpoint (arquivo zip do PyTorch) via `strings` no `data.pkl`, sem depender de metadados externos.

**Software/modelo:** Ultralytics 8.3.234, arquitetura `DetectionModel` (YOLOv8), fine-tuned a partir do checkpoint pré-treinado `yolov8n.pt`. Treinado em 02/12/2025, no Google Colab (paths `/content/eye_dataset/data.yaml` e `/content/runs/detect/train` embutidos no checkpoint).

**Dataset:** `eye_dataset` (nome genérico do dataset usado no Colab; origem exata — Roboflow, Kaggle ou outro — ainda não identificada). Duas classes apenas: `closed_eye` e `open_eye`.

**Resultado:** O modelo **não** corresponde ao NTHU-DDD + YawDD citados na seção 6.2 do TCI, e **não** possui classes de bocejo ou inclinação de cabeça — só classifica olho aberto/fechado.

**Problemas encontrados:** `config.py` documentava as classes como `"olhos_fechados"`/`"olhos_abertos"` (nomes em português), divergindo do que o modelo real retorna (`closed_eye`/`open_eye`, em inglês). Corrigido nesta sessão.

**Conclusão:** O `best.pt` atual é um placeholder/baseline de detecção binária de olhos, não o modelo final descrito no TCI. RF09 (bocejo) e RF12/RF10 (inclinação de cabeça, numeração conforme a seção) continuam não implementados porque o dataset de treino não cobre essas classes.

**Decisão resultante:** Pendente — decidir se (a) o MVP atual segue só com detecção ocular e bocejo/cabeça ficam para uma fase posterior, ou (b) inicia-se agora a coleta/anotação de NTHU-DDD + YawDD (ou outra base) para retreinar com as classes completas antes da próxima entrega.

---

## EXP-001 — Treino curto no Mac (DMD, 3 classes, 10 épocas)

**Data:** 06/10/2026

**Objetivo:** validar o pipeline completo (extração, treino, avaliação) antes do treino longo.

**Software/modelo:** YOLOv8n (`yolov8n.pt`), 640 px, batch 16, 10 épocas, treino na GPU do Mac (MPS), Ultralytics 8.4.144, Python 3.14.7, PyTorch 2.14. Avaliação e latência na CPU.

**Dataset:** DMD drowsiness (RGB, câmera do rosto), 13 participantes em 16 sessões, divisão por participante: 9 treino, 3 validação, 1 teste. Imagens: 9.087 / 3.903 / 856. Classes presentes: olhos_abertos, olhos_fechados, bocejo (`cabeca_inclinada` sem exemplos). Rótulo da classe = anotação do DMD; caixa = landmarks (MediaPipe).

**Métricas (valor bruto):**

| Conjunto | Precision | Recall | mAP@0.5 | mAP@0.5:0.95 |
|---|---|---|---|---|
| Validação (3 participantes) | 0,973 | 0,978 | 0,991 | 0,818 |
| Teste (1 participante) | 0,977 | 0,982 | 0,993 | 0,801 |

Teste por classe (P / R / F1 / mAP@0.5): olhos_abertos 0,983 / 1,000 / 0,991 / 0,995; olhos_fechados 1,000 / 0,948 / 0,973 / 0,995; bocejo 0,947 / 0,999 / 0,972 / 0,988.

Latência de inferência (CPU, imagem a imagem, 195 amostras): média 15,9 ms, p95 18,2 ms.

**Problemas encontrados e corrigidos:** MediaPipe 1.0.1 aborta no macOS com Python 3.14 (usado `.venv-mp` com Python 3.12 e MediaPipe 0.10.21 só para extração); bocejo com a mão sem caixa de boca confiável (MAR ~0, excluído da boca); medição de latência com `stream=True` repetia o mesmo valor (corrigido); sessões duplas do mesmo participante sobrescreviam frames (corrigido). Épocas 8 a 10 demoraram 53 a 100 min cada, causa desconhecida.

**Limites:** teste de 1 participante; rótulos de caixa derivados de landmarks; estados encenados.

---

## EXP-002 — Treino longo no Kaggle (DMD, 3 classes, 100 épocas)

**Data:** 06-07/10/2026. Notebook `treino-dmd-v1`, versão #1 `dmd_v1_100ep` (Save & Run All), todas as 7 células executadas sem erro.

**Software/hardware:** YOLOv8n, 640 px, batch 16, 100 épocas, GPU Tesla T4 (CUDA:0, 14.912 MiB), Ultralytics 8.4.174, Python 3.13.15, PyTorch 2.11.0+cu128, `--device 0`. Treino: 2,504 h. Mesmo dataset do EXP-001 (9.087 / 3.903 / 856 imagens; 9 / 3 / 1 participantes).

**Métricas (avaliação com `evaluate.py`, valor bruto):**

| Conjunto | Precision | Recall | mAP@0.5 | mAP@0.5:0.95 |
|---|---|---|---|---|
| Validação (3 participantes) | 0,974 | 0,986 | 0,992 | 0,835 |
| Teste (1 participante) | 0,976 | 0,991 | 0,984 | 0,826 |

| Classe | Conjunto | Precision | Recall | F1 | mAP@0.5 |
|---|---|---|---|---|---|
| olhos_abertos | val | 0,985 | 0,979 | 0,982 | 0,991 |
| olhos_fechados | val | 0,984 | 0,989 | 0,986 | 0,994 |
| bocejo | val | 0,952 | 0,990 | 0,971 | 0,990 |
| olhos_abertos | teste | 0,967 | 1,000 | 0,983 | 0,995 |
| olhos_fechados | teste | 0,996 | 0,984 | 0,990 | 0,995 |
| bocejo | teste | 0,965 | 0,989 | 0,977 | 0,963 |

Latência de inferência na GPU T4 (imagem a imagem, 195 amostras): validação média 5,9 ms / p95 6,5 ms; teste média 5,4 ms / p95 5,8 ms. O log do próprio treino traz uma validação final com mAP@0.5:0.95 = 0,833 (pequena diferença para o `evaluate.py`; não investigada).

**Limites:** os mesmos do EXP-001 (teste = 1 participante, com 90 instâncias de bocejo; caixas derivadas de landmarks; estados encenados; sem `cabeca_inclinada`).

**Artefatos:** baixados em `~/Documents/tcc/kaggle_v1` (fora do Git; contêm imagens de rostos em `*_batch*.jpg`, não enviar a IAs): `runs/dmd_v1/` (`results.csv`, `args.yaml`, `results.png`, `confusion_matrix*.png`, curvas, `weights/best.pt`), `runs/avaliacao/{val,test}/metricas.json`, `versoes.txt`. Pelo `results.csv`: 100 épocas, 2,50 h; melhor mAP@0.5:0.95 na época 67 (P 0,974, R 0,986, mAP@0.5 0,992, mAP@0.5:0.95 0,833); última época (100): P 0,973, R 0,977, mAP@0.5 0,991, mAP@0.5:0.95 0,830. Hiperparâmetros (`args.yaml`): AdamW automático (lr0 0,01 ignorado pelo modo auto), mosaic 1.0 (close_mosaic 10), degrees 5, fliplr 0,5, hsv_v 0,4, seed 0, AMP ligado.

**Modelo no app:** `best.pt` copiado para `models/dmd_v1.pt`; `config.py` aponta para ele e usa `olhos_fechados`/`olhos_abertos`.

**Verificação offline do detector do app** (`EyeDetector`, confiança 0,6, participante de teste `gA_5`, 1 frame a cada 3, só frames anotados como open/close): 1.222 frames; verdadeiro positivo 181, falso positivo 0, falso negativo 4, verdadeiro negativo 1.037 (precisão 1,000, recall 0,978, acurácia 0,997). Mede o app contra a anotação do DMD, em um único participante.

---

## Pendências em 06/10/2026 (entrega 10/10)

- Baixar e registrar os resultados do EXP-002.
- Capturas de `cabeca_inclinada` (Thiago, Kauã, Arthur) e treino v2 com as 4 classes.
- `main.py` com câmera enviando eventos à API; dashboard (Kauã).
- ESP32: cadeia Python → serial → placa e `latencia_esp32.py` (Arthur); fotos, BOM, pinout, esquemático.
- Respostas do professor (hipóteses H1/H2/H4, backend, dados, autorização dos integrantes).
- TCC: Resultados, Análise, Conclusões, Recomendações, Apêndices, Resumo; Guia do Usuário (PDF); vídeo; declaração de IA.
- Commits pendentes: `main.py`, `detector.py`, `config.py`, `events.py`, `test_events.py`, `requirements.txt`, `benchmark.py`, `training/`, `docs/`.

---

## EXP-003 — Teste integrado do app com câmera (câmera → detector → eventos → API)

**Data:** 07/10/2026. Notebook do usuário (Mac, CPU), webcam, `models/dmd_v1.pt`, API local (`uvicorn`), `config.py` com limiares 0,3 / 1,5 / 4 s.

**Resultado (dados da API, `GET /api/v1/eventos`):** 6 eventos registrados, todos `FADIGA_OLHOS_FECHADOS`, 6 de 6 enviados da fila local (`edge.db`). Níveis: 1 baixo (duração 1.002 ms), 5 alto (4.369 a 11.535 ms, `alerta_emitido = true`). Confiança do modelo 0,88 a 0,92. Telemetria: `fps_operacional` 15,0 a 15,5; `latencia_inferencia_ms` 17,5 a 18,3 (CPU).

**Observações:** o FPS operacional do laço completo (captura + inferência + desenho + janela) ficou em ~15, abaixo da meta do TCI (≥ 30 FPS); a latência de inferência isolada (~18 ms) está abaixo de 33 ms. Causa do FPS não investigada. Cenários ainda não exercitados neste teste: nível `medio` (1,5 a 4 s), reenvio após a API ficar offline, painel físico ESP32.

---

## EXP-004 — Dataset v2 do DMD (cabeça inclinada + divisão 70/20/10) — EXTRAÇÃO CONCLUÍDA, treino v2 pendente

**Data:** 07/10/2026. Código: `training/prepare_dmd.py` (varredura densa `--every-tilt`; frames com roll ≥ 15° viram `cabeca_inclinada` com a caixa do rosto, mantendo rótulos de olhos e bocejo) e `split_subjects_weighted` (participante inteiro em um só conjunto, perto de 70/20/10). Saída em `data/yolo_v2`.

**Resultado da extração (13 participantes, 16 sessões):** 15.953 imagens: treino 11.573 (72,5%), val 2.810 (17,6%), teste 1.570 (9,8%).

| Conjunto | olhos_abertos | olhos_fechados | bocejo | cabeca_inclinada |
|---|---|---|---|---|
| treino | 16.594 | 6.022 | 1.429 | 2.087 |
| val | 3.620 | 1.784 | 375 | 20 |
| teste | 2.130 | 938 | 187 | 0 |

Descartados: 7 sem rosto, 1.103 bocejo com boca fechada (MAR < 0,3).

**Cabeça inclinada por participante (caixas):** gF_23 1.860; gZ_33 178; gB_6 20; gC_14 19; gB_7 14; gA_1 11; gC_13 5. Todos em treino, exceto gB_6 (val). O teste não tem nenhum exemplo.

**Ângulo (roll) por sessão, amostra de 1 frame a cada 30 (landmarks):** mediana de 1,4 a 6,0° e 0 a 1,1% dos frames ≥ 15° na maioria das sessões; gZ_33 mediana 8,1 a 9,6° (3,7 a 3,9% ≥ 15°); **gF_23 mediana 13,2° (sessão de 11/03) e 10,2° (14/03), com 45,4% e 37,5% dos frames ≥ 15°.**

**Consequências:** (1) a classe pode ser treinada, mas 89% dos exemplos de treino vêm de um único participante (gF_23), com risco de aprender traço dessa pessoa; (2) não há como validar/testar a classe só com o DMD (val 20 caixas de 1 pessoa, teste 0): a avaliação independente dessa classe depende das gravações do grupo; (3) causa do roll alto em gF_23 não identificada (postura, geometria do rosto ou viés do cálculo); conferência visual pedida em `data/yolo_v2/preview` do `tilt_check`.

**Próximo:** zipar `data/yolo_v2`, subir nova versão do dataset no Kaggle e treinar o v2.

---

## EXP-005 — Latência do comando Python → ESP32 (placa física)

**Data:** 07/10/2026 (executado pelo Arthur). `python latencia_esp32.py --n 50`, ESP32 física detectada automaticamente na COM3 (Windows), baudrate 115200, firmware `firmware/esp32_alert/main.py` como `main.py` da placa.

**Resultado (valor bruto, 50 comandos):** média 10,07 ms; mediana 9,81 ms; p95 12,55 ms; mínimo 7,43 ms; máximo 15,09 ms.

**O que mede:** do envio do estado até a primeira linha de resposta do firmware (USB-serial + processamento na placa). Não inclui captura, inferência (EXP-003: 17,5 a 18,3 ms na CPU do Mac), laço do app (~15 FPS) nem o tempo físico de LED/buzzer. O TCI (Tabela 3) define latência do alerta como detecção do gatilho até acionamento do LED/buzzer; o intervalo completo ainda não foi medido.

**Nota (08/10/2026):** o `latencia_esp32.json` que estava na `main` (média 63,29 ms; mínimo 0,21 ms; máximo 710,96 ms) foi substituído pela execução válida (50 comandos: média 10,07 ms; mediana 9,54 ms; p95 13,20 ms; mínimo 7,76 ms; máximo 15,68 ms). A primeira execução parece não ter medido uma volta real pela serial (hipótese não verificada: firmware `main.py` ainda não rodando e eco do REPL). Os scripts passaram a gravar JSON em UTF-8 (no Windows os acentos estavam corrompidos).\n\n**Pendente:** modelo do computador, versão do Python e chip USB-serial usados pelo Arthur; repetir com n maior; medir captura → envio dentro do app.

**Divergência a confirmar (08/10/2026):** a linha "Resultado" acima (mediana 9,81; p95 12,55; mín. 7,43; máx. 15,09) não bate com o `latencia_esp32.json` versionado (mediana 9,54; p95 13,20; mín. 7,76; máx. 15,68), embora a média seja 10,07 nos dois. As tabelas do TC II (`docs/resultados_tc2.md`) usam o JSON. Arthur: confirmar qual execução vale.

---

## EXP-006 — Treino v2 no Kaggle (DMD, olhos e bocejo, 100 épocas) — CONCLUÍDO

**Data:** 07-08/10/2026. Notebook `thiagotmaia/treino-dmd-v2`, enviado e disparado pelo CLI (`kaggle kernels push -p training/kaggle`); código em `training/kaggle/`. Dataset privado `thiagotmaia/tcc-treino-dmd-v2` (v2: 11.573 / 2.810 / 1.570 imagens; 8 / 3 / 2 participantes; ~71,6 / 17,8 / 10,6% dos frames amostrados). Rótulos de cabeça lateral removidos do pacote; a classe `cabeca_inclinada` existe no `data.yaml` sem exemplos.

**Software/hardware:** YOLOv8n (72 camadas, 3.006.428 parâmetros, 8,1 GFLOPs), 640 px, batch 16, 100 épocas, `--device 0` (GPU do Kaggle), Ultralytics 8.4.174, Python 3.13.15, PyTorch 2.11.0+cu128. Treino: 2,586 h. Status final `COMPLETE`.

**Métricas (avaliação com `evaluate.py`, valor bruto):**

| Conjunto | Imagens / instâncias | Precision | Recall | mAP@0.5 | mAP@0.5:0.95 |
|---|---|---|---|---|---|
| Validação (3 participantes) | 2.810 / 5.779 | 0,963 | 0,960 | 0,986 | 0,800 |
| Teste (2 participantes) | 1.570 / 3.255 | 0,954 | 0,966 | 0,985 | 0,824 |

| Classe | Conjunto | Instâncias | Precision | Recall | F1 | mAP@0.5 |
|---|---|---|---|---|---|---|
| olhos_abertos | val | 3.620 | 0,929 | 0,985 | 0,956 | 0,987 |
| olhos_fechados | val | 1.784 | 0,995 | 0,949 | 0,971 | 0,990 |
| bocejo | val | 375 | 0,965 | 0,947 | 0,956 | 0,980 |
| olhos_abertos | teste | 2.130 | 0,937 | 1,000 | 0,968 | 0,993 |
| olhos_fechados | teste | 938 | 0,995 | 0,898 | 0,944 | 0,993 |
| bocejo | teste | 187 | 0,930 | 0,999 | 0,964 | 0,968 |

Latência de inferência na GPU do Kaggle (imagem a imagem, 195 amostras): validação média 6,0 ms / p95 8,4 ms; teste média 5,5 ms / p95 6,1 ms.

**Pelo `results.csv`:** melhor época (critério do Ultralytics) 51: P 0,963, R 0,961, mAP@0.5 0,986, mAP@0.5:0.95 0,799; última época (100): P 0,960, R 0,955, mAP@0.5 0,972, mAP@0.5:0.95 0,783. Hiperparâmetros (`args.yaml`): `optimizer=auto` (o log registra MuSGD lr 0,01, momentum 0,9; o EXP-002 registrou AdamW, não investigado), mosaic 1.0 (close_mosaic 10), degrees 5, fliplr 0,5, hsv_v 0,4, seed 0, AMP ligado. O `yolo26n.pt` baixado no Kaggle serve só ao teste de AMP do Ultralytics, não foi usado no treino.

**Limites:** sem `cabeca_inclinada` (0 exemplos); teste = 2 participantes; caixas derivadas de landmarks; estados encenados.

**Artefatos:** `kaggle kernels output thiagotmaia/treino-dmd-v2 -p ~/Documents/tcc/kaggle_v2` (fora do Git; `*_batch*.jpg` contêm rostos, não enviar a IAs): `runs/dmd_v2/` (`results.csv`, `args.yaml`, `results.png`, `confusion_matrix*.png`, curvas, `weights/best.pt`), `runs/avaliacao_v2/{val,test}/metricas.json`, `versoes.txt`, `treino-dmd-v2.log`.

**Modelo no app:** `best.pt` copiado para `models/dmd_v2.pt` (SHA-256 `7466ceb887e344f38b1384fff5882e13fb8ea6d11fdd8a8f5bb913eb838488a5`); `config.py` aponta para ele. `models/dmd_v1.pt` mantido para comparação.

---

## EXP-007 — Verificação do v2 no Mac: benchmark na CPU, decisão do app e matriz de confusão

**Data:** 08/10/2026. Máquina: MacBook Apple M5, 16 GB, macOS 26.6.2, **na bateria**; Python 3.14.7, torch 2.14.0, Ultralytics 8.4.144, inferência na CPU. Modelo `models/dmd_v2.pt`. Participantes de teste do v2: `gA_5` e `gZ_37` (pelos nomes dos arquivos em `data/yolo_v2/test`).

**(a) Benchmark na CPU** (`python benchmark.py --video <gA_5 rgb_face.mp4> --frames 300`, 10 frames de aquecimento; saída `runs/benchmark_v2_cpu.json`): inferência média 15,18 ms, mediana 15,06, p95 16,10, mín. 14,16, máx. 18,42; `detect()` completo (inferência + desenho) média 16,04 ms, p95 17,02; 62,3 FPS só de detecção (sem captura da câmera nem `imshow`).

**(b) Decisão do app contra a anotação do DMD** (`python training/verify_app.py --root ~/Documents/tcc/dmd --model <modelo> --only gA_5,gZ_37`; `EyeDetector`, confiança 0,6, 1 frame a cada 3, só frames com olho anotado aberto/fechado e sem oclusão; saída `runs/verify_app_{v1,v2}.json`). O script reproduz exatamente a verificação do EXP-002 (v1 em gA_5: 181 / 0 / 4 / 1.037).

| Modelo | Participante | Sinal | VP | FP | FN | VN | Precisão | Recall | Acurácia |
|---|---|---|---|---|---|---|---|---|---|
| v2 | gA_5 | olhos fechados | 180 | 0 | 5 | 1.037 | 1,000 | 0,973 | 0,996 |
| v2 | gZ_37 | olhos fechados | 93 | 0 | 48 | 954 | 1,000 | 0,660 | 0,956 |
| v2 | total | olhos fechados | 273 | 0 | 53 | 1.991 | 1,000 | 0,837 | 0,977 |
| v2 | gA_5 | bocejo | 52 | 7 | 15 | 1.148 | 0,881 | 0,776 | 0,982 |
| v2 | gZ_37 | bocejo | 53 | 7 | 37 | 998 | 0,883 | 0,589 | 0,960 |
| v2 | total | bocejo | 105 | 14 | 52 | 2.146 | 0,882 | 0,669 | 0,972 |
| v1 | gA_5 | olhos fechados | 181 | 0 | 4 | 1.037 | 1,000 | 0,978 | 0,997 |
| v1 | gA_5 | bocejo | 45 | 3 | 22 | 1.152 | 0,938 | 0,672 | 0,980 |

`gZ_37` estava no **treino** do v1 (split do v1: teste só `gA_5`), então v1 × v2 só é comparável em `gA_5`. Números do v1 em `gZ_37` (contaminados, não usar como teste): olhos 131 / 0 / 10 / 954; bocejo 57 / 5 / 33 / 1.000. Limite: bocejo só é contado em frames que também têm olho anotado.

**(c) Matriz de confusão do v2** (`model.val(..., plots=True)` na CPU, `data/yolo_v2`; linhas = predito, colunas = real; saída `runs/confusao_v2.json`). Ordem: olhos_abertos, olhos_fechados, bocejo, cabeca_inclinada, fundo.

| Predito \ Real (teste) | abertos | fechados | bocejo | cabeça | fundo |
|---|---|---|---|---|---|
| olhos_abertos | 2.128 | 67 | 0 | 0 | 56 |
| olhos_fechados | 0 | 815 | 0 | 0 | 14 |
| bocejo | 0 | 0 | 185 | 0 | 14 |
| cabeca_inclinada | 0 | 0 | 0 | 0 | 0 |
| fundo | 2 | 56 | 2 | 0 | 0 |

| Predito \ Real (val) | abertos | fechados | bocejo | cabeça | fundo |
|---|---|---|---|---|---|
| olhos_abertos | 3.576 | 203 | 0 | 0 | 231 |
| olhos_fechados | 3 | 1.554 | 0 | 0 | 189 |
| bocejo | 0 | 0 | 356 | 0 | 14 |
| cabeca_inclinada | 0 | 0 | 0 | 0 | 0 |
| fundo | 41 | 27 | 19 | 20 | 0 |

Cruzamento bocejo × olhos fechados (TCI, seção 6.2): 0 nos dois sentidos, em val e teste. A cópia local de `data/yolo_v2/val` ainda tem as 20 caixas de `cabeca_inclinada` que o pacote do Kaggle removeu (5.799 × 5.779 instâncias); o teste é idêntico ao do Kaggle (P 0,954, R 0,966, mAP@0.5 0,985, mAP@0.5:0.95 0,824 reproduzidos na CPU).

---

## EXP-008 — Linha de base geométrica EAR/MAR (DEC-011) contra a anotação do DMD

**Data:** 08/10/2026. Script `training/baseline_ear_mar.py` (`.venv-mp`: Python 3.12, MediaPipe 0.10.21, Face Landmarker na CPU do Apple M5). Mesmos frames e critério do `verify_app.py` (EXP-007b): 1 frame a cada 3, só frames com olho anotado aberto/fechado e sem oclusão. Olho fechado = EAR médio dos dois olhos < limiar; bocejo = MAR > limiar; sem rosto detectado = aberto/sem bocejo (0 frames sem rosto no teste, 3 na validação). Saída: `runs/baseline_ear_mar.json` (frames em `runs/baseline_ear_mar_frames.json`).

**Limiares:** (a) **calibrados** = melhor F1 só na validação do v2 (`gB_6`, `gB_9`, `gE_29`; grade EAR 0,10–0,35 passo 0,005; MAR 0,10–0,80 passo 0,01): EAR 0,185, MAR 0,43; aplicados sem mudança no teste (`gA_5`, `gZ_37`). (b) **fixos** do `prepare_dataset.py`: EAR 0,18, MAR 0,30 — origem anotada como "DMD, 2 participantes" sem dizer quais (não rastreável; pode incluir participantes de teste), por isso secundários.

| Método | Conjunto | Sinal | VP | FP | FN | VN | Precisão | Recall | F1 |
|---|---|---|---|---|---|---|---|---|---|
| EAR calibrado | teste (2 part.) | olhos fechados | 317 | 32 | 9 | 1.959 | 0,908 | 0,972 | 0,939 |
| EAR fixo | teste | olhos fechados | 317 | 25 | 9 | 1.966 | 0,927 | 0,972 | 0,949 |
| YOLO v2 (EXP-007b) | teste | olhos fechados | 273 | 0 | 53 | 1.991 | 1,000 | 0,837 | 0,912 |
| MAR calibrado | teste | bocejo | 90 | 8 | 67 | 2.152 | 0,918 | 0,573 | 0,706 |
| MAR fixo | teste | bocejo | 101 | 13 | 56 | 2.147 | 0,886 | 0,643 | 0,745 |
| YOLO v2 (EXP-007b) | teste | bocejo | 105 | 14 | 52 | 2.146 | 0,882 | 0,669 | 0,761 |

Por participante (EAR calibrado / MAR calibrado): `gA_5` olhos 181/0/4/1.037 (P 1,000 R 0,978), bocejo 45/4/22/1.151 (P 0,918 R 0,672); `gZ_37` olhos 136/32/5/922 (P 0,810 R 0,965), bocejo 45/4/45/1.001 (P 0,918 R 0,500). Validação (onde os limiares foram escolhidos, não é teste): olhos P 0,998 R 0,985; bocejo P 0,977 R 0,820.

**Latência dos landmarks** (Face Landmarker, CPU M5, por frame 1280×720): média 6,50 ms, p95 6,82 ms. YOLO v2 na mesma CPU (EXP-007a, na bateria): média 15,18 ms.

**Fatos de método a considerar na análise:** as caixas de treino do YOLO foram geradas com os mesmos landmarks do MediaPipe (EXP-001/004), e frames de bocejo com MAR < 0,3 foram descartados do treino do YOLO (`prepare_dmd.py`); a classe de cada frame vem da anotação humana do DMD em ambos os métodos. F1 do YOLO calculado a partir das contagens do EXP-007b.

---

## EXP-XXX — Nome

**Data:**

**Objetivo:**

**Hipótese:**

**Configuração:**

**Hardware:**

**Software/modelo:**

**Dataset:**

**Resultado:**

**Métricas:**

**Problemas encontrados:**

**Conclusão:**

**Decisão resultante:**

---

# 38. Registro de decisões

Toda decisão arquitetural relevante deverá ser registrada como:

```text
DEC-XXX
```

Estrutura:

**Problema**

O que precisava ser decidido?

**Alternativas**

Quais opções foram consideradas?

**Decisão**

Qual opção foi escolhida?

**Justificativa**

Por quê?

**Consequências**

O que ganhamos/perdemos?

---

# 39. Instruções para uma nova conversa com IA

Ao iniciar uma nova conversa, utilizar este documento como contexto e informar:

> Você será meu apoio técnico no desenvolvimento deste TCC.
>
> Leia integralmente o CONTEXTO_MESTRE_TCC.md antes de responder.
>
> Considere as decisões registradas como o estado atual do projeto.
>
> Não altere uma decisão arquitetural silenciosamente.
>
> Caso recomende alterar uma decisão existente, informe:
>
> 1. decisão atual;
> 2. problema encontrado;
> 3. nova proposta;
> 4. vantagens;
> 5. desvantagens;
> 6. impacto no projeto.
>
> Diferencie claramente:
>
> * o que já está implementado;
> * o que foi decidido;
> * o que é apenas proposta;
> * o que ainda precisa ser validado.
>
> Não invente resultados, benchmarks, referências ou implementações.
>
> Para informações técnicas que possam ter mudado, consulte documentação atualizada.
>
> Priorize documentação oficial e literatura científica.
>
> Não gere grandes quantidades de código sem antes entender a arquitetura existente.
>
> Ao escrever código:
>
> * mantenha separação de responsabilidades;
> * evite duplicação;
> * considere desempenho;
> * considere segurança;
> * considere testabilidade;
> * explique decisões não triviais;
> * evite abstrações desnecessárias.
>
> Não aceite soluções simplesmente porque funcionam.
>
> Questione decisões tecnicamente fracas.
>
> O projeto deve ter qualidade suficiente para que cada decisão possa ser defendida perante uma banca acadêmica.
>
> Quando uma nova decisão importante for tomada, indique exatamente qual seção deste documento deve ser atualizada.

---

# 40. Regra de continuidade

Ao final de cada sessão relevante de desenvolvimento, atualizar pelo menos:

```text
Última atualização
Decisões tomadas
Hardware atual
Pendências
Experimentos
Arquitetura, se alterada
```

O objetivo é permitir que qualquer nova conversa consiga reconstruir o estado do projeto apenas lendo este arquivo.

---

# 41. Estado atual resumido

Neste momento:

```text
TCC
│
├── Objetivo
│   └── detectar sonolência/fadiga
│
├── Captura
│   └── câmera do notebook
│
├── Processamento
│   └── notebook
│       ├── Python
│       ├── OpenCV
│       ├── YOLO
│       └── landmarks
│
├── Decisão
│   └── motor de fadiga
│
├── Hardware
│   └── ESP32 DevKit
│       ├── LED
│       ├── buzzer
│       └── possível vibração
│
├── Backend
│   └── API
│
├── Banco
│   └── PostgreSQL
│
└── Interface
    └── dashboard
```

**Próximo marco:** validar o pipeline mínimo **câmera do notebook → Python → detecção → Serial → ESP32 → alerta físico**.
