# API de eventos de fadiga

FastAPI + **PostgreSQL** (modelo do TCI: motorista, veiculo, dispositivo, viagem, evento_fadiga, alerta). Contrato: [docs/api_contract.md](../docs/api_contract.md).

## Pré-requisitos

PostgreSQL 16 rodando e um banco criado (macOS, Homebrew):

```bash
brew install postgresql@16 && brew services start postgresql@16 && createdb drowsiness
```

Alternativa sem instalar: `docker compose up -d` na raiz (ver `docker-compose.yml`) e `DATABASE_URL=postgresql://drowsiness:drowsiness@localhost:5432/drowsiness`.

## Executar

```bash
source .venv/bin/activate
pip install -r api/requirements.txt
uvicorn main:app --app-dir api --port 8000
```

- Ao subir, a API cria as tabelas (`api/schema.sql`, DDL) e cadastra dados **de exemplo, fictícios** (`api/seed_base.sql`): 1 motorista, 1 veículo, o dispositivo `EDGE-YOLO-001` e 1 viagem aberta desde 01/10/2026. Troque pelos cadastros reais da operação.
- Banco: variável `DATABASE_URL` (padrão `postgresql://localhost/drowsiness`; exemplo em `api/.env.example`).
- Swagger: http://localhost:8000/docs. CORS liberado só para `localhost`/`127.0.0.1`.

## Dados sintéticos para o dashboard

```bash
python api/seed.py
```

Insere 60 eventos **sintéticos** (dispositivos `DEMO-*`, modelo "SINTÉTICO"). Servem só para desenvolver a tela e **não podem entrar nos resultados**.

## Testes

```bash
python api/test_api.py     # usa o banco separado drowsiness_test (recriado a cada execução)
python test_events.py      # episódios de olhos fechados, bocejo e fila offline do edge
python api/test_persistencia.py  # Tabela 5: API fora -> edge.db -> API volta -> PostgreSQL (uvicorn real, porta 8765)
```

## Regras do modelo implementadas

- O `id_dispositivo` do payload é o `numero_serie` de um dispositivo ativo (senão `404`).
- Todo evento é ligado a uma viagem válida do veículo do dispositivo (RN05; senão `409`).
- `alerta_emitido = true` gera uma linha em `alerta` (tipo `ambos`).
- `enviado_api = true` e `data_envio_api` registrados na chegada.

## Diferenças em relação ao TCI (declarar no texto)

- Colunas extras em `evento_fadiga`: `duracao_ms`, `fps_operacional`, `latencia_inferencia_ms` (payload da Listagem 1).
- Entidades de cadastro (motorista, veículo, dispositivo, viagem) só têm dados de exemplo; não há API de cadastro.
- SQLite local do app (`edge.db`): tabela `Local_EventoFadiga` do TCI (+ coluna `payload` com o JSON completo para reenvio); `id_viagem` fica NULL, a API resolve a viagem.
- Hoje só `FADIGA_OLHOS_FECHADOS` e `FADIGA_BOCEJO` são gerados pelo app.
