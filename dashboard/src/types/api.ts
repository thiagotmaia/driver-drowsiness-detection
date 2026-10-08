export type EventoTipo = 'FADIGA_OLHOS_FECHADOS' | 'FADIGA_BOCEJO' | 'FADIGA_CABECA_INCLINADA'
export type NivelFadiga = 'baixo' | 'medio' | 'alto'

// A API real pode devolver null nesses campos (o dispositivo nem sempre envia telemetria).
export interface Telemetria {
  fps_operacional: number | null
  latencia_inferencia_ms: number | null
}

export interface Evento {
  id_evento: number
  id_dispositivo: string
  timestamp: string
  evento_tipo: EventoTipo
  nivel_fadiga: NivelFadiga
  duracao_ms: number
  confiabilidade_modelo: number | null
  alerta_emitido: boolean
  telemetria: Telemetria
}

export interface EventosResponse {
  itens: Evento[]
}

export interface Metricas {
  total: number
  // A API só devolve as chaves que têm pelo menos 1 evento (ex.: sem "alto" a chave não existe).
  por_tipo: Partial<Record<EventoTipo, number>>
  por_nivel: Partial<Record<NivelFadiga, number>>
  por_hora: { hora: string; total: number }[]
  por_dispositivo: { id_dispositivo: string; total: number }[]
}

export interface DashboardData {
  eventos: Evento[]
  metricas: Metricas
}

/** carregando = 1ª requisição; offline = usando dados mock */
export type ConnectionStatus = 'carregando' | 'online' | 'offline'
