CREATE TABLE IF NOT EXISTS evento_fadiga (
  id_evento              INTEGER PRIMARY KEY AUTOINCREMENT,
  id_dispositivo         TEXT    NOT NULL,
  data_hora              TEXT    NOT NULL,  -- ISO 8601 UTC, ex.: 2026-10-07T14:30:00Z
  tipo_evento            TEXT    NOT NULL CHECK (tipo_evento IN ('FADIGA_OLHOS_FECHADOS','FADIGA_BOCEJO','FADIGA_CABECA_INCLINADA')),
  nivel_fadiga           TEXT    NOT NULL CHECK (nivel_fadiga IN ('baixo','medio','alto')),
  duracao_ms             REAL    NOT NULL CHECK (duracao_ms >= 0),
  confianca_modelo       REAL    NOT NULL CHECK (confianca_modelo BETWEEN 0 AND 1),
  alerta_emitido         INTEGER NOT NULL DEFAULT 0,
  fps_operacional        REAL,
  latencia_inferencia_ms REAL
);
CREATE INDEX IF NOT EXISTS idx_evento_data_hora ON evento_fadiga (data_hora);
