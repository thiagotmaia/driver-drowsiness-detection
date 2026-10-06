"""Popula o banco com eventos SINTÉTICOS para desenvolver o dashboard. Nunca usar como resultado do TCC.

Os dispositivos têm prefixo DEMO-. Apague api/eventos.db antes da demonstração real.
"""
import random
import sqlite3
from datetime import datetime, timedelta, timezone

from main import SCHEMA, db_path

rng = random.Random(0)
agora = datetime.now(timezone.utc)
tipos = ["FADIGA_OLHOS_FECHADOS"] * 6 + ["FADIGA_BOCEJO"] * 3 + ["FADIGA_CABECA_INCLINADA"]
rows = []
for _ in range(60):
    nivel = rng.choices(["baixo", "medio", "alto"], [5, 3, 1])[0]
    dur = {"baixo": (300, 1500), "medio": (1500, 4000), "alto": (4000, 9000)}[nivel]
    ts = (agora - timedelta(minutes=rng.randint(0, 24 * 60))).strftime("%Y-%m-%dT%H:%M:%SZ")
    rows.append((rng.choice(["DEMO-001", "DEMO-002"]), ts, rng.choice(tipos), nivel, round(rng.uniform(*dur)),
                 round(rng.uniform(0.6, 0.99), 2), int(nivel != "baixo"), round(rng.uniform(24, 34), 1), round(rng.uniform(15, 40), 1)))
con = sqlite3.connect(db_path())
con.executescript(SCHEMA)
with con:
    con.executemany("INSERT INTO evento_fadiga (id_dispositivo, data_hora, tipo_evento, nivel_fadiga, duracao_ms, confianca_modelo,"
                    " alerta_emitido, fps_operacional, latencia_inferencia_ms) VALUES (?,?,?,?,?,?,?,?,?)", rows)
print(f"{len(rows)} eventos SINTÉTICOS (DEMO-*) inseridos em {db_path()}")
