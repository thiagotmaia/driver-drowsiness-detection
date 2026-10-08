import { useEffect, useRef, useState } from 'react'
import { buscarDashboard, buscarFrota } from '../services/api'
import { buscarDashboardMock, buscarFrotaMock } from '../mocks/data'
import { USAR_MOCK } from '../config'
import type { ConnectionStatus, Evento, FrotaItem, Metricas } from '../types/api'

const INTERVALO_MS = 3000
const DESTAQUE_MS = 6000

/**
 * Faz polling a cada 3 s e detecta eventos novos.
 * Se a API falhar: com VITE_USE_MOCK=true usa dados simulados (sinalizado em `simulado`);
 * caso contrário mantém os últimos dados reais e só marca a API como offline.
 */
export function useFadigaData() {
  const [eventos, setEventos] = useState<Evento[]>([])
  const [metricas, setMetricas] = useState<Metricas | null>(null)
  const [frota, setFrota] = useState<FrotaItem[]>([])
  const [status, setStatus] = useState<ConnectionStatus>('carregando')
  const [simulado, setSimulado] = useState(false)
  const [ultimaAtualizacao, setUltimaAtualizacao] = useState<Date | null>(null)
  const [novos, setNovos] = useState<Set<number>>(new Set())
  const idsVistos = useRef<Set<number> | null>(null)
  const fonteAnterior = useRef<'real' | 'simulado' | null>(null)

  useEffect(() => {
    let ativo = true
    let timer: ReturnType<typeof setTimeout>

    async function atualizar() {
      let dados
      let frotaAtual: FrotaItem[]
      let fonte: 'real' | 'simulado' = 'real'
      try {
        ;[dados, frotaAtual] = await Promise.all([buscarDashboard(), buscarFrota()])
      } catch {
        if (!USAR_MOCK) {
          if (ativo) setStatus('offline') // mantém os últimos dados reais, sem inventar nada
          return
        }
        dados = buscarDashboardMock()
        frotaAtual = buscarFrotaMock()
        fonte = 'simulado'
      }
      if (!ativo) return

      // Evento novo = id que não existia na atualização anterior (só compara se a fonte não mudou)
      if (idsVistos.current && fonteAnterior.current === fonte) {
        const ids = dados.eventos.map((e) => e.id_evento).filter((id) => !idsVistos.current!.has(id))
        if (ids.length > 0) {
          setNovos((atual) => new Set([...atual, ...ids]))
          setTimeout(() => setNovos((atual) => new Set([...atual].filter((id) => !ids.includes(id)))), DESTAQUE_MS)
        }
      }
      idsVistos.current = new Set(dados.eventos.map((e) => e.id_evento))
      fonteAnterior.current = fonte

      setEventos(dados.eventos)
      setMetricas(dados.metricas)
      setFrota(frotaAtual)
      setSimulado(fonte === 'simulado')
      setStatus(fonte === 'real' ? 'online' : 'offline')
      setUltimaAtualizacao(new Date())
    }

    async function ciclo() {
      await atualizar()
      if (ativo) timer = setTimeout(ciclo, INTERVALO_MS)
    }
    ciclo()

    return () => {
      ativo = false
      clearTimeout(timer)
    }
  }, [])

  return { eventos, metricas, frota, status, simulado, novos, ultimaAtualizacao }
}
