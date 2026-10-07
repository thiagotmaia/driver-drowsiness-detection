-- Cadastros de EXEMPLO (fictícios) para o protótipo; idempotente. Troque pelos dados reais da operação.
INSERT INTO motorista (nome, registro_funcional, status)
VALUES ('Motorista Exemplo', 'RF-0001', 'ativo') ON CONFLICT (registro_funcional) DO NOTHING;

INSERT INTO veiculo (placa, prefixo, linha, status)
VALUES ('ABC1D23', 'V-001', 'Linha Exemplo', 'ativo') ON CONFLICT (placa) DO NOTHING;

INSERT INTO dispositivo (id_veiculo, modelo, numero_serie, status, data_instalacao)
SELECT id_veiculo, 'Notebook + ESP32 DevKit', 'EDGE-YOLO-001', 'ativo', CURRENT_DATE
FROM veiculo WHERE placa = 'ABC1D23' ON CONFLICT (numero_serie) DO NOTHING;

INSERT INTO viagem (id_motorista, id_veiculo, data_inicio, data_fim, origem, destino)
SELECT m.id_motorista, v.id_veiculo, TIMESTAMP '2026-10-01 00:00:00', NULL, 'Origem Exemplo', 'Destino Exemplo'
FROM motorista m, veiculo v
WHERE m.registro_funcional = 'RF-0001' AND v.placa = 'ABC1D23'
  AND NOT EXISTS (SELECT 1 FROM viagem x WHERE x.id_veiculo = v.id_veiculo);
