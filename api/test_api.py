"""Rodar na raiz do projeto: python api/test_api.py  (usa o banco separado 'drowsiness_test', recriado a cada execução)."""
import os
import sys

import psycopg

BASE = os.environ.get("TEST_PG_BASE", "postgresql://localhost")
with psycopg.connect(f"{BASE}/postgres", autocommit=True) as c:
    if not c.execute("SELECT 1 FROM pg_database WHERE datname = 'drowsiness_test'").fetchone():
        c.execute("CREATE DATABASE drowsiness_test")
with psycopg.connect(f"{BASE}/drowsiness_test", autocommit=True) as c:
    c.execute("DROP SCHEMA public CASCADE; CREATE SCHEMA public")

os.environ["DATABASE_URL"] = f"{BASE}/drowsiness_test"
sys.path.insert(0, os.path.dirname(__file__))

from fastapi.testclient import TestClient  # noqa: E402

from main import app  # noqa: E402

EV = {"id_dispositivo": "EDGE-YOLO-001", "timestamp": "2026-10-07T14:30:00Z", "evento_tipo": "FADIGA_OLHOS_FECHADOS",
      "nivel_fadiga": "alto", "duracao_ms": 6200, "confiabilidade_modelo": 0.94, "alerta_emitido": True, "alerta_duracao_ms": 2200,
      "telemetria": {"fps_operacional": 32.4, "latencia_inferencia_ms": 28.1}}
SAIDA = {**{k: v for k, v in EV.items() if k != "alerta_duracao_ms"}, "localizacao": None}

with TestClient(app) as c:
    r = c.post("/api/v1/eventos", json=EV)
    assert r.status_code == 201 and r.json() == {"id_evento": 1}, r.text
    got = c.get("/api/v1/eventos/1").json()
    assert got == {**SAIDA, "id_evento": 1, "id_viagem": 1, "id_veiculo": 1}, got
    assert c.get("/api/v1/eventos/99").status_code == 404
    assert c.post("/api/v1/eventos", json={**EV, "confiabilidade_modelo": 1.5}).status_code == 422
    assert c.post("/api/v1/eventos", json={**EV, "evento_tipo": "OUTRO"}).status_code == 422
    assert c.post("/api/v1/eventos", json={**EV, "id_dispositivo": "NAO-EXISTE"}).status_code == 404   # dispositivo cadastrado
    assert c.post("/api/v1/eventos", json={**EV, "timestamp": "2026-09-01T10:00:00Z"}).status_code == 409  # RN05: sem viagem ativa
    c.post("/api/v1/eventos", json={**EV, "timestamp": "2026-10-07T15:10:00-03:00", "nivel_fadiga": "baixo", "evento_tipo": "FADIGA_BOCEJO",
                                    "alerta_emitido": False, "alerta_duracao_ms": None, "duracao_ms": 1500})
    itens = c.get("/api/v1/eventos").json()["itens"]
    assert [i["id_evento"] for i in itens] == [2, 1]  # 15:10-03:00 = 18:10Z, mais novo primeiro
    assert itens[0]["timestamp"] == "2026-10-07T18:10:00Z"
    assert [i["id_evento"] for i in c.get("/api/v1/eventos?desde=2026-10-07T16:00:00Z").json()["itens"]] == [2]
    assert len(c.get("/api/v1/eventos?limite=1").json()["itens"]) == 1
    assert c.get("/api/v1/eventos?limite=0").status_code == 422
    assert len(c.get("/api/v1/eventos?id_veiculo=1").json()["itens"]) == 2 and c.get("/api/v1/eventos?id_veiculo=99").json()["itens"] == []
    m = c.get("/api/v1/metricas/resumo").json()
    assert m["total"] == 2 and m["por_nivel"] == {"alto": 1, "baixo": 1}
    assert m["por_tipo"] == {"FADIGA_BOCEJO": 1, "FADIGA_OLHOS_FECHADOS": 1}
    assert m["por_hora"] == [{"hora": "14", "total": 1}, {"hora": "18", "total": 1}]
    assert m["por_dispositivo"] == [{"id_dispositivo": "EDGE-YOLO-001", "total": 2}]
    assert m["por_motorista"] == [{"motorista": "Motorista Exemplo", "total": 2}]
    # frota sem GPS: veículo em viagem, último evento = bocejo (18:10Z), sem posição
    f = c.get("/api/v1/frota").json()["itens"]
    assert len(f) == 1 and f[0]["placa"] == "ABC1D23" and f[0]["em_viagem"] and f[0]["motorista"] == "Motorista Exemplo", f
    assert f[0]["ultimo_evento"] == {"timestamp": "2026-10-07T18:10:00Z", "evento_tipo": "FADIGA_BOCEJO", "nivel_fadiga": "baixo"}
    assert f[0]["ultima_posicao"] is None
    # GPS (NEO-6M): posição vai no evento, volta no GET e vira a última posição da frota
    gps = {"latitude": -23.550123, "longitude": -46.633308}
    SEM_ALERTA = {"alerta_emitido": False, "alerta_duracao_ms": None}
    r = c.post("/api/v1/eventos", json={**EV, **SEM_ALERTA, "timestamp": "2026-10-07T18:20:00Z", "localizacao": gps})
    assert r.status_code == 201 and c.get(f"/api/v1/eventos/{r.json()['id_evento']}").json()["localizacao"] == gps
    assert c.post("/api/v1/eventos", json={**EV, "localizacao": {"latitude": 91, "longitude": 0}}).status_code == 422
    c.post("/api/v1/eventos", json={**EV, **SEM_ALERTA, "timestamp": "2026-10-07T18:30:00Z"})  # evento mais novo sem fix
    f = c.get("/api/v1/frota").json()["itens"][0]
    assert f["ultimo_evento"]["timestamp"] == "2026-10-07T18:30:00Z"
    assert f["ultima_posicao"] == {"timestamp": "2026-10-07T18:20:00Z", **gps}  # mantém a última posição conhecida
    ok = c.get("/api/v1/eventos", headers={"Origin": "http://localhost:5173"})
    assert ok.headers.get("access-control-allow-origin") == "http://localhost:5173"
    assert "access-control-allow-origin" not in c.get("/api/v1/eventos", headers={"Origin": "http://exemplo.com"}).headers

with psycopg.connect(f"{BASE}/drowsiness_test") as d:   # regras do modelo do TCI
    a = d.execute("SELECT * FROM alerta").fetchall()
    assert len(a) == 1 and a[0][2] == "ambos" and str(a[0][3]) == "2026-10-07 14:30:04" and float(a[0][5]) == 2.2, a  # alerta começou 4 s após o início
    ev = d.execute("SELECT tempo_olhos_fechados, enviado_api, data_envio_api IS NOT NULL FROM evento_fadiga ORDER BY id_evento").fetchall()
    assert float(ev[0][0]) == 6.2 and ev[1][0] is None and all(x[1] and x[2] for x in ev)
    for bad in ("INSERT INTO motorista (nome, registro_funcional, status) VALUES ('x', 'RF-0001', 'ativo')",   # UNIQUE
                "INSERT INTO evento_fadiga (id_viagem, id_dispositivo, data_hora, tipo_evento, nivel_fadiga, confianca_modelo, alerta_emitido,"
                " enviado_api, duracao_ms) VALUES (999, 1, now(), 'FADIGA_BOCEJO', 'baixo', 0.5, false, true, 1)"):                  # FK
        try:
            d.execute(bad); raise SystemExit("restrição do banco NÃO bloqueou: " + bad[:40])
        except psycopg.Error:
            d.rollback()
print("OK: API em PostgreSQL (contrato, validação, RN05, alerta, restrições do modelo, métricas, frota/GPS, CORS)")
