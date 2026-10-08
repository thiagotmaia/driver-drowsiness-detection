"""Tabela 5 do TCI (persistência após quebra de conexão), com API real (uvicorn) e PostgreSQL.

Rodar na raiz do projeto: python api/test_persistencia.py  (usa o banco 'drowsiness_test', recriado a cada execução).
Roteiro: API fora -> evento fica no edge.db -> API sobe -> reenvio grava no PostgreSQL -> API reinicia -> registro continua lá.
"""
import os
import subprocess
import sys
import tempfile
import time

import psycopg
import requests

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from events import EventStore  # noqa: E402

BASE = os.environ.get("TEST_PG_BASE", "postgresql://localhost")
URL = "http://127.0.0.1:8765"
with psycopg.connect(f"{BASE}/postgres", autocommit=True) as c:
    if not c.execute("SELECT 1 FROM pg_database WHERE datname = 'drowsiness_test'").fetchone():
        c.execute("CREATE DATABASE drowsiness_test")
with psycopg.connect(f"{BASE}/drowsiness_test", autocommit=True) as c:
    c.execute("DROP SCHEMA public CASCADE; CREATE SCHEMA public")


def post(p):
    requests.post(f"{URL}/api/v1/eventos", json=p, timeout=2).raise_for_status()


def subir_api():
    env = {**os.environ, "DATABASE_URL": f"{BASE}/drowsiness_test"}
    proc = subprocess.Popen([sys.executable, "-m", "uvicorn", "main:app", "--app-dir", "api", "--port", "8765"],
                            env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(50):
        try:
            requests.get(f"{URL}/api/v1/metricas/resumo", timeout=1)
            return proc
        except requests.ConnectionError:
            time.sleep(0.2)
    proc.kill()
    raise SystemExit("API não subiu")


EV = {"id_dispositivo": "EDGE-YOLO-001", "timestamp": "2026-10-08T14:30:00Z", "evento_tipo": "FADIGA_OLHOS_FECHADOS",
      "nivel_fadiga": "alto", "duracao_ms": 6200, "confiabilidade_modelo": 0.94, "alerta_emitido": True, "alerta_duracao_ms": 2200,
      "telemetria": {"fps_operacional": 15.0, "latencia_inferencia_ms": 18.0}}

store = EventStore(os.path.join(tempfile.mkdtemp(), "edge.db"))
store.add(EV)
assert store.flush(post) == 0 and store.pendentes() == 1
print("1. API fora: envio falhou, evento guardado em Local_EventoFadiga (sincronizado = 0)")

api = subir_api()
try:
    assert store.flush(post) == 1 and store.pendentes() == 0
    print("2. API de volta: reenvio OK (HTTP 201), sincronizado = 1")
    store.add({**EV, "timestamp": "2026-09-01T10:00:00Z"})  # antes da viagem: API responde 409 (RN05)
    store.add({**EV, "timestamp": "2026-10-08T15:00:00Z"})
    assert store.flush(post) == 1 and store.pendentes() == 0 and store.rejeitados() == 1
    print("2b. Evento sem viagem: HTTP 409 -> guardado como rejeitado (sincronizado = 2), o seguinte chegou")
finally:
    api.terminate(); api.wait()

api = subir_api()  # reinício do backend: o dado tem de estar no disco, não em memória
try:
    r = requests.get(f"{URL}/api/v1/eventos/1", timeout=2)
    assert r.status_code == 200 and r.json()["timestamp"] == "2026-10-08T14:30:00Z", r.text
    print("3. API reiniciada: GET /api/v1/eventos/1 -> 200, registro físico recuperado do PostgreSQL")
finally:
    api.terminate(); api.wait()
print("OK: persistência após quebra de conexão (Tabela 5)")
