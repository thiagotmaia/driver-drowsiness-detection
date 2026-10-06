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
  "telemetria": { "fps_operacional": 32.4, "latencia_inferencia_ms": 28.1 }
}
```

- `evento_tipo`: `FADIGA_OLHOS_FECHADOS` | `FADIGA_BOCEJO` | `FADIGA_CABECA_INCLINADA`
- `nivel_fadiga`: `baixo` | `medio` | `alto`. A Listagem 1 do TCI não traz esse campo, mas o banco exige (EventoFadiga.nivel_fadiga); acrescentado aqui. Mapeamento a partir dos estados do ESP32: 1 -> baixo, 2 -> medio, 3 -> alto (estado 0 não gera evento).
- Resposta: `{"id_evento": 123}`

## GET /api/v1/eventos/{id}  ->  200 OK

Devolve o mesmo JSON do POST, mais `id_evento`.

## GET /api/v1/eventos?limite=50&desde=2026-10-07T00:00:00Z  ->  200 OK

Lista, do mais novo para o mais antigo: `{"itens": [ ...eventos... ]}`. Alimenta o feed de alertas (polling a cada 2-5 s).

## GET /api/v1/metricas/resumo  ->  200 OK

```json
{
  "total": 37,
  "por_tipo": { "FADIGA_OLHOS_FECHADOS": 30, "FADIGA_BOCEJO": 5, "FADIGA_CABECA_INCLINADA": 2 },
  "por_nivel": { "baixo": 20, "medio": 12, "alto": 5 },
  "por_hora": [ { "hora": "14", "total": 9 } ],
  "por_dispositivo": [ { "id_dispositivo": "EDGE-YOLO-001", "total": 37 } ]
}
```

## Escopo do dashboard (TCI 6.5), por prioridade

1. **Feed de alertas**: tabela com hora, tipo, nível (cor), duração, confiança e dispositivo; atualiza sozinho a cada 2-5 s; destaca eventos novos.
2. **Cards de resumo**: total de eventos e total por nível.
3. **Gráficos de barras**: eventos por faixa horária e por dispositivo/motorista.
4. **Desempenho do edge** (opcional, ajuda na demo): último `fps_operacional` e `latencia_inferencia_ms` recebidos.
5. **Status da frota**: no TCI é mockup (sem GPS). Tabela de dispositivos com último evento; marcar como "mockup".
6. Estados de tela: carregando, sem eventos, API fora do ar.

Pronto quando: sobe com um comando documentado, funciona com dados de exemplo e com o backend real, e há capturas de tela para o guia.

A stack é livre: o contrato é só HTTP + JSON. Se o dashboard rodar em porta diferente da API, o backend habilita CORS para essa origem.
