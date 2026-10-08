"""Popula o PostgreSQL com eventos SINTÉTICOS para desenvolver o dashboard. Nunca usar como resultado do TCC.

Cria os dispositivos DEMO-001/DEMO-002 (modelo 'SINTÉTICO'). Para remover: DELETE FROM dispositivo WHERE modelo = 'SINTÉTICO' (após apagar seus eventos).
"""
import random
from datetime import datetime, timedelta, timezone

from main import connect

rng = random.Random(0)
agora = datetime.now(timezone.utc).replace(tzinfo=None)
tipos = ["FADIGA_OLHOS_FECHADOS"] * 6 + ["FADIGA_BOCEJO"] * 3 + ["FADIGA_CABECA_INCLINADA"]
with connect() as con:
    veic = con.execute("SELECT id_veiculo FROM veiculo WHERE placa = 'ABC1D23'").fetchone()["id_veiculo"]
    viagem = con.execute("SELECT id_viagem FROM viagem WHERE id_veiculo = %s ORDER BY data_inicio DESC LIMIT 1", (veic,)).fetchone()["id_viagem"]
    ids = {}
    for serie in ("DEMO-001", "DEMO-002"):
        con.execute("INSERT INTO dispositivo (id_veiculo, modelo, numero_serie, status) VALUES (%s, 'SINTÉTICO', %s, 'ativo') "
                    "ON CONFLICT (numero_serie) DO NOTHING", (veic, serie))
        ids[serie] = con.execute("SELECT id_dispositivo FROM dispositivo WHERE numero_serie = %s", (serie,)).fetchone()["id_dispositivo"]
    for _ in range(60):
        nivel = rng.choices(["baixo", "medio", "alto"], [5, 3, 1])[0]
        dur = round(rng.uniform(*{"baixo": (300, 1500), "medio": (1500, 4000), "alto": (4000, 9000)}[nivel]))
        tipo = rng.choice(tipos)
        con.execute(
            "INSERT INTO evento_fadiga (id_viagem, id_dispositivo, data_hora, tipo_evento, nivel_fadiga, tempo_olhos_fechados, confianca_modelo,"
            " alerta_emitido, enviado_api, data_envio_api, duracao_ms, fps_operacional, latencia_inferencia_ms) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,TRUE,%s,%s,%s,%s)",
            (viagem, ids[rng.choice(list(ids))], agora - timedelta(minutes=rng.randint(0, 24 * 60)), tipo, nivel,
             round(dur / 1000, 2) if tipo == "FADIGA_OLHOS_FECHADOS" else None, round(rng.uniform(0.6, 0.99), 2), nivel == "alto",
             agora, dur, round(rng.uniform(24, 34), 1), round(rng.uniform(15, 40), 1)))
print("60 eventos SINTÉTICOS (DEMO-*) inseridos.")
