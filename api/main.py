"""API REST (FastAPI + PostgreSQL) que recebe e consulta os eventos de fadiga.

Endpoints: POST /api/v1/eventos, GET /api/v1/eventos, GET /api/v1/eventos/{id},
GET /api/v1/metricas/resumo e GET /api/v1/frota (consumidos pelo dashboard/).
Banco pela variável DATABASE_URL; o schema.sql é aplicado na inicialização.
Contrato em docs/api_contract.md. Executar com: uvicorn api.main:app.
Testes: python api/test_api.py e python api/test_persistencia.py (banco drowsiness_test).
"""
import os
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Literal

import psycopg
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from psycopg.rows import dict_row
from pydantic import BaseModel, Field

HERE = Path(__file__).parent
SCHEMA = (HERE / "schema.sql").read_text()
SEED_BASE = (HERE / "seed_base.sql").read_text()


def dsn():
    return os.environ.get("DATABASE_URL", "postgresql://localhost/drowsiness")


def connect():
    # ponytail: uma conexão por requisição; usar pool (psycopg_pool) se a vazão exigir.
    return psycopg.connect(dsn(), row_factory=dict_row)


@asynccontextmanager
async def lifespan(_):
    with connect() as con:
        con.execute(SCHEMA)
        con.execute(SEED_BASE)
    yield


app = FastAPI(title="API de eventos de fadiga", version="2", lifespan=lifespan)
# Só origens locais (qualquer porta): o dashboard roda na máquina do operador.
app.add_middleware(CORSMiddleware, allow_origin_regex=r"http://(localhost|127\.0\.0\.1)(:\d+)?", allow_methods=["*"], allow_headers=["*"])


class Telemetria(BaseModel):
    fps_operacional: float | None = None
    latencia_inferencia_ms: float | None = None


class Localizacao(BaseModel):
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)


class EventoIn(BaseModel):
    id_dispositivo: str = Field(min_length=1, max_length=50, description="número de série do dispositivo")
    timestamp: datetime
    evento_tipo: Literal["FADIGA_OLHOS_FECHADOS", "FADIGA_BOCEJO", "FADIGA_CABECA_INCLINADA"]
    nivel_fadiga: Literal["baixo", "medio", "alto"]
    duracao_ms: float = Field(ge=0)
    confiabilidade_modelo: float = Field(ge=0, le=1)
    alerta_emitido: bool = False
    alerta_duracao_ms: float | None = Field(default=None, ge=0)
    telemetria: Telemetria = Telemetria()
    localizacao: Localizacao | None = None  # GPS do ESP32; None sem GPS ou sem fix


def utc_naive(ts: datetime) -> datetime:
    ts = ts.replace(tzinfo=timezone.utc) if ts.tzinfo is None else ts.astimezone(timezone.utc)
    return ts.replace(tzinfo=None)


SELECT_EVENTO = """
SELECT e.*, d.numero_serie, v.id_veiculo
FROM evento_fadiga e
JOIN dispositivo d ON d.id_dispositivo = e.id_dispositivo
JOIN viagem v ON v.id_viagem = e.id_viagem
"""


def to_json(r):
    f = lambda x: None if x is None else float(x)
    return {
        "id_evento": r["id_evento"], "id_dispositivo": r["numero_serie"], "id_viagem": r["id_viagem"], "id_veiculo": r["id_veiculo"],
        "timestamp": r["data_hora"].strftime("%Y-%m-%dT%H:%M:%SZ"), "evento_tipo": r["tipo_evento"], "nivel_fadiga": r["nivel_fadiga"],
        "duracao_ms": float(r["duracao_ms"]), "confiabilidade_modelo": f(r["confianca_modelo"]), "alerta_emitido": r["alerta_emitido"],
        "telemetria": {"fps_operacional": f(r["fps_operacional"]), "latencia_inferencia_ms": f(r["latencia_inferencia_ms"])},
        "localizacao": None if r["latitude"] is None else {"latitude": f(r["latitude"]), "longitude": f(r["longitude"])},
    }


@app.post("/api/v1/eventos", status_code=201)
def criar_evento(e: EventoIn):
    ts = utc_naive(e.timestamp)
    with connect() as con:
        disp = con.execute("SELECT id_dispositivo, id_veiculo FROM dispositivo WHERE numero_serie = %s AND status = 'ativo'",
                           (e.id_dispositivo,)).fetchone()
        if disp is None:
            raise HTTPException(404, f"Dispositivo '{e.id_dispositivo}' não cadastrado ou inativo")
        viagem = con.execute(
            "SELECT id_viagem FROM viagem WHERE id_veiculo = %s AND data_inicio <= %s AND (data_fim IS NULL OR data_fim >= %s)"
            " ORDER BY data_inicio DESC LIMIT 1", (disp["id_veiculo"], ts, ts)).fetchone()
        if viagem is None:  # RN05: todo evento pertence a uma viagem válida
            raise HTTPException(409, "Não há viagem ativa para o veículo do dispositivo no instante do evento")
        fechados = round(e.duracao_ms / 1000, 2) if e.evento_tipo == "FADIGA_OLHOS_FECHADOS" else None
        evento = con.execute(
            "INSERT INTO evento_fadiga (id_viagem, id_dispositivo, data_hora, tipo_evento, nivel_fadiga, tempo_olhos_fechados,"
            " confianca_modelo, alerta_emitido, enviado_api, data_envio_api, duracao_ms, fps_operacional, latencia_inferencia_ms,"
            " latitude, longitude) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,TRUE,%s,%s,%s,%s,%s,%s) RETURNING id_evento",
            (viagem["id_viagem"], disp["id_dispositivo"], ts, e.evento_tipo, e.nivel_fadiga, fechados, e.confiabilidade_modelo,
             e.alerta_emitido, datetime.now(timezone.utc).replace(tzinfo=None), round(e.duracao_ms), e.telemetria.fps_operacional,
             e.telemetria.latencia_inferencia_ms, e.localizacao and e.localizacao.latitude,
             e.localizacao and e.localizacao.longitude)).fetchone()
        if e.alerta_emitido:
            ms_ate_alerta = e.duracao_ms - (e.alerta_duracao_ms or 0)
            con.execute(
                "INSERT INTO alerta (id_evento, tipo_alerta, data_hora_alerta, status_alerta, tempo_duracao) VALUES (%s,'ambos',%s,'encerrado',%s)",
                (evento["id_evento"], ts + timedelta(milliseconds=ms_ate_alerta),
                 None if e.alerta_duracao_ms is None else round(e.alerta_duracao_ms / 1000, 2)))
        return {"id_evento": evento["id_evento"]}


@app.get("/api/v1/eventos/{id_evento}")
def obter_evento(id_evento: int):
    with connect() as con:
        r = con.execute(SELECT_EVENTO + " WHERE e.id_evento = %s", (id_evento,)).fetchone()
    if r is None:
        raise HTTPException(404, "Evento não encontrado")
    return to_json(r)


@app.get("/api/v1/eventos")
def listar_eventos(limite: int = Query(50, ge=1, le=500), desde: datetime | None = None, id_veiculo: int | None = None):
    where, args = [], []
    if desde:
        where.append("e.data_hora >= %s"); args.append(utc_naive(desde))
    if id_veiculo:
        where.append("v.id_veiculo = %s"); args.append(id_veiculo)
    sql = SELECT_EVENTO + (" WHERE " + " AND ".join(where) if where else "") + " ORDER BY e.data_hora DESC, e.id_evento DESC LIMIT %s"
    with connect() as con:
        rows = con.execute(sql, args + [limite]).fetchall()
    return {"itens": [to_json(r) for r in rows]}


@app.get("/api/v1/metricas/resumo")
def resumo():
    def agrupar(con, expr, join=""):
        rows = con.execute(f"SELECT {expr} AS k, COUNT(*) AS n FROM evento_fadiga e {join} GROUP BY 1 ORDER BY 2 DESC, 1").fetchall()
        return [(r["k"], r["n"]) for r in rows]

    with connect() as con:
        por_hora = con.execute("SELECT to_char(data_hora, 'HH24') AS k, COUNT(*) AS n FROM evento_fadiga GROUP BY 1 ORDER BY 1").fetchall()
        return {
            "total": con.execute("SELECT COUNT(*) AS n FROM evento_fadiga").fetchone()["n"],
            "por_tipo": dict(agrupar(con, "e.tipo_evento")),
            "por_nivel": dict(agrupar(con, "e.nivel_fadiga")),
            "por_hora": [{"hora": r["k"], "total": r["n"]} for r in por_hora],
            "por_dispositivo": [{"id_dispositivo": k, "total": n} for k, n in
                                agrupar(con, "d.numero_serie", "JOIN dispositivo d ON d.id_dispositivo = e.id_dispositivo")],
            "por_motorista": [{"motorista": k, "total": n} for k, n in
                              agrupar(con, "m.nome", "JOIN viagem v ON v.id_viagem = e.id_viagem JOIN motorista m ON m.id_motorista = v.id_motorista")],
        }


FROTA = """
SELECT ve.id_veiculo, ve.placa, ve.prefixo, ve.linha, ve.status, vi.id_viagem, m.nome AS motorista,
       ue.data_hora AS ultimo_evento_em, ue.tipo_evento, ue.nivel_fadiga,
       up.data_hora AS posicao_em, up.latitude, up.longitude
FROM veiculo ve
LEFT JOIN LATERAL (SELECT * FROM viagem v WHERE v.id_veiculo = ve.id_veiculo AND v.data_fim IS NULL
                   ORDER BY v.data_inicio DESC LIMIT 1) vi ON TRUE
LEFT JOIN motorista m ON m.id_motorista = vi.id_motorista
LEFT JOIN LATERAL (SELECT e.* FROM evento_fadiga e JOIN viagem v ON v.id_viagem = e.id_viagem
                   WHERE v.id_veiculo = ve.id_veiculo ORDER BY e.data_hora DESC, e.id_evento DESC LIMIT 1) ue ON TRUE
LEFT JOIN LATERAL (SELECT e.* FROM evento_fadiga e JOIN viagem v ON v.id_viagem = e.id_viagem
                   WHERE v.id_veiculo = ve.id_veiculo AND e.latitude IS NOT NULL
                   ORDER BY e.data_hora DESC, e.id_evento DESC LIMIT 1) up ON TRUE
ORDER BY ve.prefixo
"""


@app.get("/api/v1/frota")
def frota():
    """Tabela 6 (Status da Frota): veículos, viagem aberta e motorista, último evento e última posição de GPS recebida."""
    iso = lambda d: None if d is None else d.strftime("%Y-%m-%dT%H:%M:%SZ")
    with connect() as con:
        rows = con.execute(FROTA).fetchall()
    return {"itens": [{
        "id_veiculo": r["id_veiculo"], "placa": r["placa"], "prefixo": r["prefixo"], "linha": r["linha"], "status": r["status"],
        "em_viagem": r["id_viagem"] is not None, "id_viagem": r["id_viagem"], "motorista": r["motorista"],
        "ultimo_evento": None if r["ultimo_evento_em"] is None else
        {"timestamp": iso(r["ultimo_evento_em"]), "evento_tipo": r["tipo_evento"], "nivel_fadiga": r["nivel_fadiga"]},
        "ultima_posicao": None if r["latitude"] is None else
        {"timestamp": iso(r["posicao_em"]), "latitude": float(r["latitude"]), "longitude": float(r["longitude"])},
    } for r in rows]}
