"""Rodar na raiz do projeto: python api/test_api.py"""
import os
import sys
import tempfile

os.environ["DB_PATH"] = os.path.join(tempfile.mkdtemp(), "teste.db")
sys.path.insert(0, os.path.dirname(__file__))

from fastapi.testclient import TestClient  # noqa: E402

from main import app  # noqa: E402

EV = {"id_dispositivo": "EDGE-YOLO-001", "timestamp": "2026-10-07T14:30:00Z", "evento_tipo": "FADIGA_OLHOS_FECHADOS",
      "nivel_fadiga": "alto", "duracao_ms": 4200, "confiabilidade_modelo": 0.94, "alerta_emitido": True,
      "telemetria": {"fps_operacional": 32.4, "latencia_inferencia_ms": 28.1}}

with TestClient(app) as c:
    r = c.post("/api/v1/eventos", json=EV)
    assert r.status_code == 201 and r.json() == {"id_evento": 1}
    got = c.get("/api/v1/eventos/1")
    assert got.status_code == 200 and got.json() == {**EV, "id_evento": 1}
    assert c.get("/api/v1/eventos/99").status_code == 404
    assert c.post("/api/v1/eventos", json={**EV, "confiabilidade_modelo": 1.5}).status_code == 422
    assert c.post("/api/v1/eventos", json={**EV, "evento_tipo": "OUTRO"}).status_code == 422
    c.post("/api/v1/eventos", json={**EV, "timestamp": "2026-10-07T15:10:00-03:00", "nivel_fadiga": "baixo", "evento_tipo": "FADIGA_BOCEJO"})
    itens = c.get("/api/v1/eventos").json()["itens"]
    assert [i["id_evento"] for i in itens] == [2, 1]  # 15:10-03:00 = 18:10Z, mais novo primeiro
    assert itens[0]["timestamp"] == "2026-10-07T18:10:00Z"
    assert [i["id_evento"] for i in c.get("/api/v1/eventos?desde=2026-10-07T16:00:00Z").json()["itens"]] == [2]
    assert len(c.get("/api/v1/eventos?limite=1").json()["itens"]) == 1
    assert c.get("/api/v1/eventos?limite=0").status_code == 422
    m = c.get("/api/v1/metricas/resumo").json()
    assert m["total"] == 2 and m["por_nivel"] == {"alto": 1, "baixo": 1}
    assert m["por_tipo"] == {"FADIGA_OLHOS_FECHADOS": 1, "FADIGA_BOCEJO": 1}
    assert m["por_hora"] == [{"hora": "14", "total": 1}, {"hora": "18", "total": 1}]
    assert m["por_dispositivo"] == [{"id_dispositivo": "EDGE-YOLO-001", "total": 2}]
    ok = c.get("/api/v1/eventos", headers={"Origin": "http://localhost:5173"})
    assert ok.headers.get("access-control-allow-origin") == "http://localhost:5173"
    assert "access-control-allow-origin" not in c.get("/api/v1/eventos", headers={"Origin": "http://exemplo.com"}).headers
print("OK: API (contrato, validação, filtros, métricas, CORS)")
