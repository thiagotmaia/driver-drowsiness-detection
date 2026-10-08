import type { DashboardData, Evento, EventoTipo, FrotaItem, Metricas, NivelFadiga } from '../types/api'

const TIPOS: EventoTipo[] = ['FADIGA_OLHOS_FECHADOS', 'FADIGA_OLHOS_FECHADOS', 'FADIGA_BOCEJO', 'FADIGA_CABECA_INCLINADA']
const NIVEIS: NivelFadiga[] = ['baixo', 'baixo', 'medio', 'alto']
const DISPOSITIVOS = ['EDGE-YOLO-001', 'EDGE-YOLO-002', 'EDGE-YOLO-003']
// No mock, cada dispositivo pertence a um motorista fictício (na API real vem da viagem).
const motoristaDe = (idDispositivo: string) => `Motorista Simulado ${idDispositivo.slice(-1)}`

function sortear<T>(lista: T[]): T {
  return lista[Math.floor(Math.random() * lista.length)]
}
const entre = (min: number, max: number, casas = 1) => +(min + Math.random() * (max - min)).toFixed(casas)

let proximoId = 1

function criarEvento(data: Date): Evento {
  const nivel = sortear(NIVEIS)
  return {
    id_evento: proximoId++,
    id_dispositivo: sortear(DISPOSITIVOS),
    timestamp: data.toISOString(),
    evento_tipo: sortear(TIPOS),
    nivel_fadiga: nivel,
    duracao_ms: Math.round(entre(800, 4800, 0)),
    confiabilidade_modelo: entre(0.7, 0.99, 2),
    alerta_emitido: nivel !== 'baixo',
    telemetria: { fps_operacional: entre(28, 35), latencia_inferencia_ms: entre(22, 34) },
  }
}

// Histórico inicial: 30 eventos nas últimas horas, do mais novo para o mais antigo
let eventos: Evento[] = Array.from({ length: 30 }, (_, i) =>
  criarEvento(new Date(Date.now() - (30 - i) * 7 * 60_000)),
).reverse()

/** Mesma conta que a API faz no backend, para o mock ter formato idêntico ao real. */
export function calcularMetricas(lista: Evento[]): Metricas {
  const porTipo: Record<EventoTipo, number> = { FADIGA_OLHOS_FECHADOS: 0, FADIGA_BOCEJO: 0, FADIGA_CABECA_INCLINADA: 0 }
  const porNivel: Record<NivelFadiga, number> = { baixo: 0, medio: 0, alto: 0 }
  const horas = new Map<string, number>()
  const dispositivos = new Map<string, number>()
  const motoristas = new Map<string, number>()
  for (const e of lista) {
    porTipo[e.evento_tipo]++
    porNivel[e.nivel_fadiga]++
    const hora = String(new Date(e.timestamp).getHours()).padStart(2, '0')
    horas.set(hora, (horas.get(hora) ?? 0) + 1)
    dispositivos.set(e.id_dispositivo, (dispositivos.get(e.id_dispositivo) ?? 0) + 1)
    motoristas.set(motoristaDe(e.id_dispositivo), (motoristas.get(motoristaDe(e.id_dispositivo)) ?? 0) + 1)
  }
  return {
    total: lista.length,
    por_tipo: porTipo,
    por_nivel: porNivel,
    por_hora: [...horas].map(([hora, total]) => ({ hora, total })).sort((a, b) => a.hora.localeCompare(b.hora)),
    por_dispositivo: [...dispositivos].map(([id_dispositivo, total]) => ({ id_dispositivo, total })),
    por_motorista: [...motoristas].map(([motorista, total]) => ({ motorista, total })),
  }
}

/** A cada chamada há 35% de chance de "chegar" um evento novo, para demonstrar o destaque visual. */
export function buscarDashboardMock(): DashboardData {
  if (Math.random() < 0.35) eventos = [criarEvento(new Date()), ...eventos].slice(0, 50)
  return { eventos, metricas: calcularMetricas(eventos) }
}

/** Frota simulada: um veículo por dispositivo, sem posição (o mock não inventa coordenadas de GPS). */
export function buscarFrotaMock(): FrotaItem[] {
  return DISPOSITIVOS.map((id, i) => {
    const ultimo = eventos.find((e) => e.id_dispositivo === id)
    return {
      id_veiculo: i + 1, placa: `SIM${i + 1}A00`, prefixo: `V-00${i + 1}`, linha: 'Linha Simulada', status: 'ativo',
      em_viagem: true, id_viagem: i + 1, motorista: motoristaDe(id),
      ultimo_evento: ultimo ? { timestamp: ultimo.timestamp, evento_tipo: ultimo.evento_tipo, nivel_fadiga: ultimo.nivel_fadiga } : null,
      ultima_posicao: null,
    }
  })
}
