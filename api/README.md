# API de eventos de fadiga

FastAPI + SQLite. Contrato dos endpoints: [docs/api_contract.md](../docs/api_contract.md).

## Executar

```bash
source .venv/bin/activate
pip install -r api/requirements.txt
uvicorn main:app --app-dir api --port 8000
```

- Documentação interativa (Swagger): http://localhost:8000/docs
- O banco é criado sozinho em `api/eventos.db` pelo script `api/schema.sql` (DDL). Outro caminho: variável `DB_PATH`.
- CORS liberado só para `localhost` e `127.0.0.1` (qualquer porta).

## Dados de exemplo para o dashboard

```bash
python api/seed.py
```

Insere 60 eventos **sintéticos** (dispositivos `DEMO-*`). Servem só para desenvolver a tela e **não podem entrar nos resultados**. Antes da demonstração real, apague `api/eventos.db`.

## Testes

```bash
python api/test_api.py     # contrato, validação, filtros, métricas, CORS
python test_events.py      # episódios de olhos fechados e fila offline do edge
```

## Fluxo real

`main.py` -> `events.py` (grava em `edge.db`, envia em thread separada, reenvia a cada 5 s se a API estiver fora) -> `POST /api/v1/eventos` -> `api/eventos.db` -> dashboard.
O endereço da API fica em `config.API_URL` (vazio desativa o envio).

## Diferenças em relação ao TCI (declarar no texto)

- Servidor usa **SQLite**, não PostgreSQL.
- Uma tabela (`evento_fadiga`) em vez do modelo completo Motorista/Veículo/Viagem/Dispositivo/EventoFadiga/Alerta.
- Hoje só o evento `FADIGA_OLHOS_FECHADOS` é gerado pelo `main.py`; bocejo e cabeça inclinada dependem do novo modelo.
