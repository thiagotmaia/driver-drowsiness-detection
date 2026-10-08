-- Modelo lógico do TCI (3.7.2 e dicionário de dados), PostgreSQL.
CREATE TABLE IF NOT EXISTS motorista (
  id_motorista       SERIAL PRIMARY KEY,
  nome               VARCHAR(100) NOT NULL,
  registro_funcional VARCHAR(30)  NOT NULL UNIQUE,
  status             VARCHAR(20)  NOT NULL CHECK (status IN ('ativo', 'inativo'))
);

CREATE TABLE IF NOT EXISTS veiculo (
  id_veiculo SERIAL PRIMARY KEY,
  placa      VARCHAR(10) NOT NULL UNIQUE,
  prefixo    VARCHAR(20) NOT NULL UNIQUE,
  linha      VARCHAR(30),
  status     VARCHAR(20) NOT NULL
);

CREATE TABLE IF NOT EXISTS dispositivo (
  id_dispositivo  SERIAL PRIMARY KEY,
  id_veiculo      INTEGER     NOT NULL REFERENCES veiculo (id_veiculo),
  modelo          VARCHAR(50) NOT NULL,
  numero_serie    VARCHAR(50) NOT NULL UNIQUE,
  status          VARCHAR(20) NOT NULL CHECK (status IN ('ativo', 'inativo', 'manutencao')),
  data_instalacao DATE
);

CREATE TABLE IF NOT EXISTS viagem (
  id_viagem    SERIAL PRIMARY KEY,
  id_motorista INTEGER   NOT NULL REFERENCES motorista (id_motorista),
  id_veiculo   INTEGER   NOT NULL REFERENCES veiculo (id_veiculo),
  data_inicio  TIMESTAMP NOT NULL,
  data_fim     TIMESTAMP,
  origem       VARCHAR(100),
  destino      VARCHAR(100)
);

CREATE TABLE IF NOT EXISTS evento_fadiga (
  id_evento            SERIAL PRIMARY KEY,
  id_viagem            INTEGER      NOT NULL REFERENCES viagem (id_viagem),
  id_dispositivo       INTEGER      NOT NULL REFERENCES dispositivo (id_dispositivo),
  data_hora            TIMESTAMP    NOT NULL,  -- UTC
  tipo_evento          VARCHAR(30)  NOT NULL CHECK (tipo_evento IN ('FADIGA_OLHOS_FECHADOS', 'FADIGA_BOCEJO', 'FADIGA_CABECA_INCLINADA')),
  nivel_fadiga         VARCHAR(20)  NOT NULL CHECK (nivel_fadiga IN ('baixo', 'medio', 'alto')),
  tempo_olhos_fechados DECIMAL(5,2),           -- segundos; só para FADIGA_OLHOS_FECHADOS
  confianca_modelo     DECIMAL(5,2) NOT NULL CHECK (confianca_modelo BETWEEN 0 AND 1),
  alerta_emitido       BOOLEAN      NOT NULL,
  enviado_api          BOOLEAN      NOT NULL,
  data_envio_api       TIMESTAMP,
  -- extensões em relação ao dicionário do TCI (payload da Listagem 1: duração e telemetria)
  duracao_ms             INTEGER NOT NULL CHECK (duracao_ms >= 0),
  fps_operacional        DECIMAL(6,2),
  latencia_inferencia_ms DECIMAL(8,2),
  -- extensão: posição do GPS NEO-6M ligado ao ESP32 no instante do evento (NULL sem GPS ou sem fix)
  latitude               DECIMAL(9,6) CHECK (latitude BETWEEN -90 AND 90),
  longitude              DECIMAL(9,6) CHECK (longitude BETWEEN -180 AND 180)
);
-- bancos criados antes da extensão de GPS
ALTER TABLE evento_fadiga ADD COLUMN IF NOT EXISTS latitude  DECIMAL(9,6) CHECK (latitude BETWEEN -90 AND 90);
ALTER TABLE evento_fadiga ADD COLUMN IF NOT EXISTS longitude DECIMAL(9,6) CHECK (longitude BETWEEN -180 AND 180);
CREATE INDEX IF NOT EXISTS idx_evento_data_hora ON evento_fadiga (data_hora);
CREATE INDEX IF NOT EXISTS idx_evento_viagem ON evento_fadiga (id_viagem);
CREATE INDEX IF NOT EXISTS idx_evento_dispositivo ON evento_fadiga (id_dispositivo);

CREATE TABLE IF NOT EXISTS alerta (
  id_alerta        SERIAL PRIMARY KEY,
  id_evento        INTEGER     NOT NULL REFERENCES evento_fadiga (id_evento) ON DELETE CASCADE,
  tipo_alerta      VARCHAR(20) NOT NULL CHECK (tipo_alerta IN ('sonoro', 'visual', 'ambos')),
  data_hora_alerta TIMESTAMP   NOT NULL,
  status_alerta    VARCHAR(20) NOT NULL CHECK (status_alerta IN ('emitido', 'encerrado', 'falhou')),
  tempo_duracao    DECIMAL(5,2)
);
