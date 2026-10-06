import os
import sqlite3
from contextlib import asynccontextmanager, closing
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

SCHEMA = Path(__file__).with_name("schema.sql").read_text()


def db_path():
    return os.environ.get("DB_PATH", str(Path(__file__).with_name("eventos.db")))


def connect():
    con = sqlite3.connect(db_path())
    con.row_factory = sqlite3.Row
    return con


@asynccontextmanager
async def lifespan(_):
    with closing(connect()) as con:
        con.executescript(SCHEMA)
    yield


app = FastAPI(title="API de eventos de fadiga", version="1", lifespan=lifespan)
# Só origens locais (qualquer porta): o dashboard roda na máquina do operador.
app.add_middleware(CORSMiddleware, allow_origin_regex=r"http://(localhost|127\.0\.0\.1)(:\d+)?", allow_methods=["*"], allow_headers=["*"])


class Telemetria(BaseModel):
    fps_operacional: float | None = None
    latencia_inferencia_ms: float | None = None


class EventoIn(BaseModel):
    id_dispositivo: str = Field(min_length=1, max_length=50)
    timestamp: datetime
    evento_tipo: Literal["FADIGA_OLHOS_FECHADOS", "FADIGA_BOCEJO", "FADIGA_CABECA_INCLINADA"]
    nivel_fadiga: Literal["baixo", "medio", "alto"]
    duracao_ms: float = Field(ge=0)
    confiabilidade_modelo: float = Field(ge=0, le=1)
    alerta_emitido: bool = False
    telemetria: Telemetria = Telemetria()


def utc(ts: datetime) -> str:
    ts = ts.replace(tzinfo=timezone.utc) if ts.tzinfo is None else ts.astimezone(timezone.utc)
    return ts.strftime("%Y-%m-%dT%H:%M:%SZ")


def to_json(r):
    return {
        "id_evento": r["id_evento"], "id_dispositivo": r["id_dispositivo"], "timestamp": r["data_hora"],
        "evento_tipo": r["tipo_evento"], "nivel_fadiga": r["nivel_fadiga"], "duracao_ms": r["duracao_ms"],
        "confiabilidade_modelo": r["confianca_modelo"], "alerta_emitido": bool(r["alerta_emitido"]),
        "telemetria": {"fps_operacional": r["fps_operacional"], "latencia_inferencia_ms": r["latencia_inferencia_ms"]},
    }


@app.post("/api/v1/eventos", status_code=201)
def criar_evento(e: EventoIn):
    with closing(connect()) as con, con:
        cur = con.execute(
            "INSERT INTO evento_fadiga (id_dispositivo, data_hora, tipo_evento, nivel_fadiga, duracao_ms, confianca_modelo,"
            " alerta_emitido, fps_operacional, latencia_inferencia_ms) VALUES (?,?,?,?,?,?,?,?,?)",
            (e.id_dispositivo, utc(e.timestamp), e.evento_tipo, e.nivel_fadiga, e.duracao_ms, e.confiabilidade_modelo,
             int(e.alerta_emitido), e.telemetria.fps_operacional, e.telemetria.latencia_inferencia_ms),
        )
        return {"id_evento": cur.lastrowid}


@app.get("/api/v1/eventos/{id_evento}")
def obter_evento(id_evento: int):
    with closing(connect()) as con:
        r = con.execute("SELECT * FROM evento_fadiga WHERE id_evento = ?", (id_evento,)).fetchone()
    if r is None:
        raise HTTPException(404, "Evento não encontrado")
    return to_json(r)


@app.get("/api/v1/eventos")
def listar_eventos(limite: int = Query(50, ge=1, le=500), desde: datetime | None = None):
    sql, args = "SELECT * FROM evento_fadiga", []
    if desde:
        sql, args = sql + " WHERE data_hora >= ?", [utc(desde)]
    with closing(connect()) as con:
        rows = con.execute(sql + " ORDER BY data_hora DESC, id_evento DESC LIMIT ?", args + [limite]).fetchall()
    return {"itens": [to_json(r) for r in rows]}


@app.get("/api/v1/metricas/resumo")
def resumo():
    def agrupar(con, coluna):
        return {r[0]: r[1] for r in con.execute(f"SELECT {coluna}, COUNT(*) FROM evento_fadiga GROUP BY 1")}

    with closing(connect()) as con:
        return {
            "total": con.execute("SELECT COUNT(*) FROM evento_fadiga").fetchone()[0],
            "por_tipo": agrupar(con, "tipo_evento"),
            "por_nivel": agrupar(con, "nivel_fadiga"),
            "por_hora": [{"hora": h, "total": n} for h, n in con.execute(
                "SELECT substr(data_hora, 12, 2), COUNT(*) FROM evento_fadiga GROUP BY 1 ORDER BY 1")],
            "por_dispositivo": [{"id_dispositivo": d, "total": n} for d, n in con.execute(
                "SELECT id_dispositivo, COUNT(*) FROM evento_fadiga GROUP BY 1 ORDER BY 2 DESC")],
        }
