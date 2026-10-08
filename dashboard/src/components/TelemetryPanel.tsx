import { Gauge, Timer } from 'lucide-react'
import type { Evento } from '../types/api'
import Panel from './Panel'

const valorOuTraco = (valor: number | null, unidade: string) =>
  valor === null ? '—' : `${valor.toFixed(1)} ${unidade}`

export default function TelemetryPanel({ evento }: { evento?: Evento }) {
  return (
    <Panel titulo="Telemetria do Edge AI" Icon={Gauge}>
      {!evento ? (
        <p className="py-6 text-center text-slate-400">Sem dados de telemetria</p>
      ) : (
        <div className="space-y-4">
          <div>
            <p className="flex items-center gap-1 text-xs text-slate-400"><Gauge className="h-3 w-3" /> FPS operacional</p>
            <p className="text-3xl font-bold text-sky-300">{valorOuTraco(evento.telemetria.fps_operacional, 'FPS')}</p>
          </div>
          <div>
            <p className="flex items-center gap-1 text-xs text-slate-400"><Timer className="h-3 w-3" /> Latência de inferência</p>
            <p className="text-3xl font-bold text-sky-300">{valorOuTraco(evento.telemetria.latencia_inferencia_ms, 'ms')}</p>
          </div>
          <p className="text-xs text-slate-500">Evento #{evento.id_evento} · {evento.id_dispositivo}</p>
        </div>
      )}
    </Panel>
  )
}
