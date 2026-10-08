import type { DashboardData, EventosResponse, FrotaItem, Metricas } from '../types/api'

// Único lugar do projeto que conhece a URL da API.
// VITE_API_URL vazio = chamadas relativas (usa o proxy do vite.config.ts).
const BASE_URL = import.meta.env.VITE_API_URL ?? 'http://localhost:8000'
const TIMEOUT_MS = 2500 // menor que o intervalo de 3 s do polling

async function get<T>(caminho: string): Promise<T> {
  const controller = new AbortController()
  const timer = setTimeout(() => controller.abort(), TIMEOUT_MS)
  try {
    const resposta = await fetch(`${BASE_URL}${caminho}`, { signal: controller.signal })
    if (!resposta.ok) throw new Error(`HTTP ${resposta.status} em ${caminho}`)
    return (await resposta.json()) as T
  } finally {
    clearTimeout(timer)
  }
}

/** A API agrupa por hora em UTC; converte o rótulo para o fuso do navegador (ex.: 00 UTC vira 21 em Brasília). */
function horaLocal(horaUtc: string): string {
  const data = new Date()
  data.setUTCHours(Number(horaUtc), 0, 0, 0)
  return String(data.getHours()).padStart(2, '0')
}

export async function buscarDashboard(limite = 50): Promise<DashboardData> {
  const [eventos, metricas] = await Promise.all([
    get<EventosResponse>(`/api/v1/eventos?limite=${limite}`),
    get<Metricas>('/api/v1/metricas/resumo'),
  ])
  const porHora = metricas.por_hora
    .map((h) => ({ hora: horaLocal(h.hora), total: h.total }))
    .sort((a, b) => a.hora.localeCompare(b.hora))
  return { eventos: eventos.itens, metricas: { ...metricas, por_hora: porHora } }
}

export async function buscarFrota(): Promise<FrotaItem[]> {
  return (await get<{ itens: FrotaItem[] }>('/api/v1/frota')).itens
}
