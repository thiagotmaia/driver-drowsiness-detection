import { Truck } from 'lucide-react'
import type { ReactNode } from 'react'
import type { ConnectionStatus } from '../types/api'
import { formatarHora } from '../utils/fadiga'

const ESTADOS: Record<ConnectionStatus, { texto: string; ponto: string }> = {
  carregando: { texto: 'Conectando…', ponto: 'bg-slate-400' },
  online: { texto: 'API Online', ponto: 'bg-emerald-400' },
  offline: { texto: 'API Offline', ponto: 'bg-red-500' },
}

interface Props {
  status: ConnectionStatus
  simulado: boolean
  ultimaAtualizacao: Date | null
  acao?: ReactNode // ex.: botão de exportar
}

export default function Header({ status, simulado, ultimaAtualizacao, acao }: Props) {
  const { texto, ponto } = ESTADOS[status]
  return (
    <header className="border-b border-slate-800 bg-slate-900/80 px-4 py-4 backdrop-blur lg:px-6">
      <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-3">
        <h1 className="flex items-center gap-2 text-lg font-bold sm:text-xl">
          <Truck className="h-6 w-6 text-sky-400" />
          Monitoramento de Fadiga — Frota Inteligente
        </h1>
        <div className="flex flex-wrap items-center gap-2 text-sm">
          {acao}
          {ultimaAtualizacao && (
            <span className="text-xs text-slate-400">Atualizado às {formatarHora(ultimaAtualizacao.toISOString())}</span>
          )}
          <span className="flex items-center gap-2 rounded-full bg-slate-800 px-3 py-1">
            <span className={`h-2.5 w-2.5 rounded-full ${ponto}`} />
            {texto}
          </span>
          {simulado && (
            <span className="flex items-center gap-2 rounded-full bg-amber-500/15 px-3 py-1 text-amber-300">
              <span className="h-2.5 w-2.5 rounded-full bg-amber-400" />
              Usando dados simulados
            </span>
          )}
        </div>
      </div>
    </header>
  )
}
