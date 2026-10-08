import { BellRing, BellOff, Clock, Cpu, Timer } from 'lucide-react'
import { ehSintetico } from '../config'
import type { Evento } from '../types/api'
import { NIVEL, TIPO, formatarDuracao, formatarHora } from '../utils/fadiga'

export default function AlertItem({ evento, novo }: { evento: Evento; novo: boolean }) {
  const nivel = NIVEL[evento.nivel_fadiga]
  const { label, Icon } = TIPO[evento.evento_tipo]
  const destaque = novo
    ? 'animate-novo ring-2 ring-sky-400'
    : evento.nivel_fadiga === 'alto'
      ? 'bg-red-500/10 ring-1 ring-red-500/40'
      : 'bg-slate-800/50'

  return (
    <li className={`rounded-lg border-l-4 p-3 text-sm transition-shadow ${nivel.borda} ${destaque}`}>
      <div className="flex flex-wrap items-center justify-between gap-2">
        <span className="flex items-center gap-2 font-semibold">
          <Icon className="h-4 w-4" />
          {label}
          <span className="font-normal text-slate-400">#{evento.id_evento}</span>
          {novo && <span className="rounded bg-sky-500 px-1.5 py-0.5 text-[10px] font-bold text-white">NOVO</span>}
          {ehSintetico(evento.id_dispositivo) && (
            <span className="rounded bg-amber-500/20 px-1.5 py-0.5 text-[10px] font-bold text-amber-300">SINTÉTICO</span>
          )}
        </span>
        <span className={`rounded-full px-2.5 py-0.5 text-xs font-medium ring-1 ${nivel.badge}`}>
          Fadiga {nivel.label}
        </span>
      </div>
      <div className="mt-2 flex flex-wrap gap-x-4 gap-y-1 text-xs text-slate-400">
        <span className="flex items-center gap-1"><Cpu className="h-3 w-3" />{evento.id_dispositivo}</span>
        <span className="flex items-center gap-1"><Clock className="h-3 w-3" />{formatarHora(evento.timestamp)}</span>
        <span className="flex items-center gap-1"><Timer className="h-3 w-3" />{formatarDuracao(evento.duracao_ms)}</span>
        <span>Confiabilidade: {evento.confiabilidade_modelo === null ? '—' : `${(evento.confiabilidade_modelo * 100).toFixed(0)}%`}</span>
        <span className={`flex items-center gap-1 ${evento.alerta_emitido ? 'text-red-300' : ''}`}>
          {evento.alerta_emitido ? <BellRing className="h-3 w-3" /> : <BellOff className="h-3 w-3" />}
          {evento.alerta_emitido ? 'Alerta emitido' : 'Sem alerta'}
        </span>
      </div>
    </li>
  )
}
