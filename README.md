# Driver Drowsiness Detection

Sistema para detecção de sonolência e fadiga de motoristas utilizando visão computacional, inteligência artificial e integração com hardware embarcado.

O projeto faz parte de um Trabalho de Conclusão de Curso e está sendo desenvolvido de forma incremental, com foco não apenas na detecção visual, mas também em desempenho, arquitetura, métricas, segurança, integração com ESP32 e análise de eventos.

---

## Sobre o projeto

A proposta é monitorar o motorista em tempo real por meio de uma câmera e identificar sinais associados à sonolência e à perda de atenção.

Entre os sinais estudados estão:

* fechamento prolongado dos olhos;
* microsono;
* bocejos;
* frequência e duração do fechamento ocular;
* orientação da cabeça;
* desvio de atenção;
* combinação temporal de diferentes sinais de fadiga.

Quando uma condição de risco é identificada, o sistema poderá emitir alertas locais e físicos, além de registrar o evento para análise posterior.

---

## Estado atual

### Implementado

Atualmente o protótipo possui:

* captura de vídeo pela câmera do notebook;
* processamento utilizando OpenCV;
* modelo YOLO para detecção ocular;
* identificação de olhos fechados;
* temporização do período de fechamento;
* alerta visual;
* alerta sonoro utilizando `pygame`;
* interface em tempo real sobre o vídeo.

O fluxo atual é:

```text
Câmera do notebook
        ↓
      OpenCV
        ↓
       YOLO
        ↓
Detecção dos olhos
        ↓
Análise do tempo
        ↓
Alerta visual/sonoro
```

---

## Em desenvolvimento

As próximas evoluções incluem:

* refatoração da arquitetura atual;
* separação entre captura, detecção e regras de fadiga;
* comunicação serial com ESP32;
* LEDs e buzzer físico;
* detecção de microsono;
* landmarks faciais;
* análise de bocejo;
* diferenciação entre bocejo e fala;
* análise da orientação da cabeça;
* detecção de desvio de atenção;
* motor de decisão para classificação dos níveis de fadiga;
* coleta de métricas de desempenho.

---

## Planejado

Também fazem parte da evolução prevista:

* API para recebimento de eventos;
* PostgreSQL;
* dashboard de monitoramento;
* histórico de eventos;
* métricas por motorista e período;
* benchmarks de latência;
* análise de FPS;
* avaliação de Precision e Recall;
* mAP do modelo;
* testes de carga da API e banco de dados;
* avaliação futura de execução em Edge AI.

---

# Arquitetura

A arquitetura planejada separa as responsabilidades do sistema.

```text
                     CÂMERA
                       ↓
                VISÃO COMPUTACIONAL
                OpenCV / YOLO
                       ↓
               ANÁLISE DE SINAIS
                       ↓
               MOTOR DE FADIGA
                  ↙          ↘
                 ↓            ↓
              ESP32          API
                 ↓            ↓
         Alertas físicos   PostgreSQL
                              ↓
                          Dashboard
```

O processamento principal de visão computacional será executado inicialmente no notebook.

O ESP32 será utilizado como controlador dos dispositivos físicos de alerta, e não como responsável pela execução do modelo principal de IA.

---

# Hardware

## Disponível atualmente

* notebook;
* câmera integrada;
* ESP32 DevKit / ESP32 ESP-32S;
* kit de prototipagem.

## Possíveis componentes adicionais

* LEDs;
* buzzer;
* motor vibratório;
* display OLED;
* componentes eletrônicos necessários para acionamento seguro.

A comunicação inicial entre notebook e ESP32 será realizada por USB utilizando comunicação serial.

Exemplo:

```text
Python
   ↓
"DANGER"
   ↓
Serial USB
   ↓
ESP32
   ↓
LED + buzzer + vibração
```

---

# Tecnologias

## Visão computacional

* Python
* OpenCV
* Ultralytics YOLO

## Áudio

* pygame

## Hardware

* ESP32
* comunicação Serial

## Tecnologias em avaliação

* MediaPipe;
* FastAPI;
* PostgreSQL;
* React;
* Docker.

A presença nesta seção não significa necessariamente que todas essas tecnologias já estejam implementadas.

---

# Requisitos técnicos

O projeto possui metas iniciais de desempenho que deverão ser validadas experimentalmente.

### Captura e processamento

Meta:

```text
FPS >= 30
```

Como referência:

```text
1000 ms / 30 FPS ≈ 33,3 ms
```

FPS e latência serão medidos separadamente.

### Microsono

Requisito inicial em estudo:

```text
fechamento ocular > 1500 ms
```

Após a confirmação de uma condição crítica, a meta é gerar o alerta com baixa latência.

Os thresholds definitivos deverão ser sustentados por literatura científica e resultados experimentais.

---

# Métricas

O sistema será avaliado utilizando métricas quantitativas.

Para os modelos de visão computacional:

* Precision;
* Recall;
* F1-score;
* mAP@0.5;
* mAP@0.5:0.95;
* matriz de confusão.

Para desempenho:

* FPS;
* latência média;
* latência mínima e máxima;
* P95/P99 quando aplicável;
* consumo computacional.

Também serão analisados:

* falsos positivos;
* falsos negativos;
* desempenho sob diferentes condições de iluminação;
* impacto da distância e posição do rosto.

---

# Estrutura atual

O protótipo ainda está em processo de refatoração.

```text
driver-drowsiness-detection/
│
├── README.md
├── CONTEXTO_MESTRE_TCC.md
├── requirements.txt
│
├── main.py
├── detector.py
├── alert.py
├── config.py
│
├── best.pt
├── alarm.wav
│
└── docs/
```

A estrutura será gradualmente migrada para uma arquitetura modular semelhante a:

```text
vision/
└── src/
    └── drowsiness/
        ├── capture/
        ├── detection/
        ├── fatigue/
        ├── alerts/
        ├── hardware/
        ├── models/
        └── config/
```

O objetivo é evitar concentração excessiva de responsabilidades em arquivos únicos e tornar o sistema mais fácil de testar, evoluir e explicar tecnicamente.

---

# Executando o protótipo atual

## Requisitos

Recomenda-se utilizar um ambiente virtual Python.

Criar:

```bash
python3 -m venv .venv
```

Ativar no macOS/Linux:

```bash
source .venv/bin/activate
```

Instalar as dependências:

```bash
pip install -r requirements.txt
```

Executar:

```bash
python main.py
```

A aplicação deverá solicitar acesso à câmera caso seja a primeira execução no sistema operacional.

---

# Funcionamento atual

O arquivo `detector.py` carrega o modelo YOLO e analisa as detecções realizadas em cada frame.

Quando uma classe correspondente a olhos fechados é identificada, o sistema retorna esse estado para a aplicação principal.

O `main.py` controla a duração do fechamento ocular.

Quando o período definido é atingido, o sistema:

* altera a interface visual;
* exibe estado crítico;
* reproduz o alerta sonoro.

Essa implementação representa o baseline atual e será refatorada sem mudança inicial de comportamento.

---

# Estratégia de desenvolvimento

O projeto será desenvolvido de forma incremental.

## MVP atual

```text
Câmera
↓
YOLO
↓
Olhos fechados
↓
Temporização
↓
Alerta
```

## Próximo MVP

```text
Câmera
↓
Detecção
↓
Motor de fadiga
↓
ESP32
↓
Alerta físico
```

## Evoluções seguintes

```text
Landmarks
↓
Bocejo
↓
Cabeça / atenção
↓
Motor de decisão
↓
API
↓
PostgreSQL
↓
Dashboard
```

---

# Roadmap

* [x] Captura da câmera do notebook.
* [x] Detecção com YOLO.
* [x] Identificação de olhos fechados.
* [x] Alerta sonoro.
* [ ] Refatorar arquitetura.
* [ ] Criar testes automatizados.
* [ ] Medir FPS e latência do baseline.
* [ ] Integrar ESP32 via Serial.
* [ ] Implementar alerta físico.
* [ ] Implementar lógica de microsono.
* [ ] Avaliar landmarks faciais.
* [ ] Implementar detecção de bocejo.
* [ ] Implementar análise de atenção.
* [ ] Criar motor de fadiga.
* [ ] Criar API.
* [ ] Integrar PostgreSQL.
* [ ] Desenvolver dashboard.
* [ ] Executar benchmarks.
* [ ] Consolidar resultados experimentais.

---

# Organização do Git

A branch `main` deve representar o estado estável do projeto.

Novas funcionalidades deverão ser desenvolvidas em branches específicas.

Exemplos:

```text
feat/esp32-serial
feat/yawn-detection
feat/api-events
refactor/vision-architecture
test/fatigue-engine
docs/architecture
```

O fluxo recomendado é:

```text
branch
↓
desenvolvimento
↓
commit
↓
push
↓
Pull Request
↓
review
↓
main
```

---

# Convenção de commits

O projeto utiliza uma convenção baseada em Conventional Commits.

Exemplos:

```text
feat: add ESP32 serial communication
```

```text
fix: correct camera initialization
```

```text
refactor: separate fatigue engine
```

```text
test: add microsleep unit tests
```

```text
perf: reduce inference latency
```

```text
docs: update project architecture
```

```text
chore: update dependencies
```

---

# Documentação técnica

O arquivo:

```text
CONTEXTO_MESTRE_TCC.md
```

mantém o contexto técnico completo do projeto.

Ele contém:

* decisões arquiteturais;
* requisitos;
* pendências;
* experimentos;
* hardware;
* métricas;
* roadmap;
* regras de desenvolvimento.

Decisões relevantes deverão ser documentadas durante a evolução do projeto.

---

# Origem do protótipo

O estado inicial deste projeto utiliza como referência uma implementação anterior de reconhecimento de sonolência.

A partir dessa base, o sistema está sendo reorganizado e expandido para atender aos objetivos acadêmicos e técnicos do TCC, incluindo arquitetura modular, análise temporal de fadiga, hardware embarcado, métricas de desempenho, persistência de eventos e monitoramento.

A origem e utilização de código de terceiros deverão respeitar as permissões e condições aplicáveis ao projeto original.

---

# Aviso

Este projeto possui finalidade acadêmica e experimental.

O sistema não deve ser considerado um dispositivo de segurança automotiva certificado nem utilizado como substituto de sistemas homologados de monitoramento de motoristas.
