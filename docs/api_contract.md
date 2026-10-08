# Contrato da API de eventos (v1)

Base: `http://localhost:8000`. Fonte dos nomes: TCI (Tabela 5, Listagem 1 e dicionário de dados).
Quem faz o dashboard desenvolve contra este contrato usando dados de exemplo; o backend entrega a mesma forma.

## POST /api/v1/eventos  ->  201 Created

```json
{
  "id_dispositivo": "EDGE-YOLO-001",
  "timestamp": "2026-10-07T14:30:00Z",
  "evento_tipo": "FADIGA_OLHOS_FECHADOS",
  "nivel_fadiga": "alto",
  "duracao_ms": 4200,
  "confiabilidade_modelo": 0.94,
  "alerta_emitido": true,
  "alerta_duracao_ms": 2200,
  "telemetria": { "fps_operacional": 32.4, "latencia_inferencia_ms": 28.1 },
  "localizacao": { "latitude": -23.550123, "longitude": -46.633308 }
}
```

- `evento_tipo`: `FADIGA_OLHOS_FECHADOS` | `FADIGA_BOCEJO` | `FADIGA_CABECA_INCLINADA`
- `nivel_fadiga`: `baixo` | `medio` | `alto`. A Listagem 1 do TCI não traz esse campo, mas o banco exige (EventoFadiga.nivel_fadiga); acrescentado aqui. Mapeamento a partir dos estados do ESP32: 1 -> baixo, 2 -> medio, 3 -> alto (estado 0 não gera evento).
- `id_dispositivo` é o **número de série** de um dispositivo cadastrado e ativo (`dispositivo.numero_serie`); o exemplo de cadastro é `EDGE-YOLO-001`.
- `alerta_duracao_ms` (opcional): quanto tempo o alarme ficou ligado; só com `alerta_emitido: true`. Gera uma linha em `alerta`.
- Regras (TCI): `404` se o dispositivo não existe/está inativo; `409` se não há viagem ativa do veículo no instante do evento (RN05); `422` para dados inválidos.
- `localizacao` (opcional): posição do GPS NEO-6M ligado ao ESP32 no instante do evento; `null`/ausente sem GPS ou sem fix (posição com mais de 10 s não é enviada). `422` fora de -90..90 / -180..180. Extensão em relação à Listagem 1 do TCI.
- Resposta: `{"id_evento": 123}`

## GET /api/v1/eventos/{id}  ->  200 OK

Devolve o mesmo JSON do POST (sem `alerta_duracao_ms`, com `localizacao: null` quando não houve GPS), mais `id_evento`, `id_viagem` e `id_veiculo`.

## GET /api/v1/eventos?limite=50&desde=2026-10-07T00:00:00Z&id_veiculo=1  ->  200 OK

Lista, do mais novo para o mais antigo: `{"itens": [ ...eventos... ]}`. Alimenta o feed de alertas (polling a cada 2-5 s).

## GET /api/v1/metricas/resumo  ->  200 OK

```json
{
  "total": 37,
  "por_tipo": { "FADIGA_OLHOS_FECHADOS": 30, "FADIGA_BOCEJO": 5, "FADIGA_CABECA_INCLINADA": 2 },
  "por_nivel": { "baixo": 20, "medio": 12, "alto": 5 },
  "por_hora": [ { "hora": "14", "total": 9 } ],
  "por_dispositivo": [ { "id_dispositivo": "EDGE-YOLO-001", "total": 37 } ],
  "por_motorista": [ { "motorista": "Motorista Exemplo", "total": 37 } ]
}
```

## GET /api/v1/frota  ->  200 OK

Status da Frota (TCI Tabela 6): um item por veículo cadastrado, com dados reais do banco.

```json
{
  "itens": [{
    "id_veiculo": 1, "placa": "ABC1D23", "prefixo": "V-001", "linha": "Linha Exemplo", "status": "ativo",
    "em_viagem": true, "id_viagem": 1, "motorista": "Motorista Exemplo",
    "ultimo_evento": { "timestamp": "2026-10-07T18:30:00Z", "evento_tipo": "FADIGA_OLHOS_FECHADOS", "nivel_fadiga": "alto" },
    "ultima_posicao": { "timestamp": "2026-10-07T18:20:00Z", "latitude": -23.550123, "longitude": -46.633308 }
  }]
}
```

- `em_viagem`: há viagem aberta (`data_fim` nula) para o veículo; `motorista` é o dessa viagem (`null` fora de viagem).
- `ultimo_evento` / `ultima_posicao`: `null` se não houver. `ultima_posicao` é a do evento **mais recente que tinha GPS**, que pode ser mais antigo que `ultimo_evento`: mostrar o horário da posição junto do pin.
- A posição só é atualizada quando sai um evento de fadiga (não há rastreamento contínuo).

### Para o dashboard (Kauã): trocar o mockup do `FleetStatus`

1. Buscar `GET /api/v1/frota` no mesmo polling de 3 s e tipar a resposta acima em `src/types/api.ts`.
2. Tabela: placa/prefixo, motorista, "em viagem", último evento (tipo, nível, hora); tirar "(Mockup)" do título.
3. Mapa (ex.: `react-leaflet` + tiles do OpenStreetMap): um pin por veículo com `ultima_posicao`, popup com placa, motorista, nível do último evento e **horário da posição**. Sem posição: "sem GPS".
4. Trocar "Eventos por Dispositivo" por "Eventos por Motorista" (`por_motorista`, já devolvido pelo `/metricas/resumo`) — critério da Tabela 6.

## Escopo do dashboard (TCI 6.5), por prioridade

1. **Feed de alertas**: tabela com hora, tipo, nível (cor), duração, confiança e dispositivo; atualiza sozinho a cada 2-5 s; destaca eventos novos.
2. **Cards de resumo**: total de eventos e total por nível.
3. **Gráficos de barras**: eventos por faixa horária e por dispositivo/motorista.
4. **Desempenho do edge** (opcional, ajuda na demo): último `fps_operacional` e `latencia_inferencia_ms` recebidos.
5. **Status da frota**: `GET /api/v1/frota` (veículos, viagem/motorista, último evento, última posição do GPS) e mapa.
6. Estados de tela: carregando, sem eventos, API fora do ar.

Pronto quando: sobe com um comando documentado, funciona com dados de exemplo e com o backend real, e há capturas de tela para o guia.

A stack é livre: o contrato é só HTTP + JSON. Se o dashboard rodar em porta diferente da API, o backend habilita CORS para essa origem.
