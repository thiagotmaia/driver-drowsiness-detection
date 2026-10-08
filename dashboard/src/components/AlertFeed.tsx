import { Siren } from 'lucide-react'
import type { Evento } from '../types/api'
import AlertItem from './AlertItem'
import Panel from './Panel'

export default function AlertFeed({ eventos, novos }: { eventos: Evento[]; novos: Set<number> }) {
  return (
    <Panel titulo="Feed de Alertas" Icon={Siren} className="lg:col-span-2">
      {eventos.length === 0 ? (
        <p className="py-10 text-center text-slate-400">Nenhum evento de fadiga registrado.</p>
      ) : (
        <ul className="max-h-[32rem] space-y-2 overflow-y-auto pr-1">
          {eventos.map((e) => (
            <AlertItem key={e.id_evento} evento={e} novo={novos.has(e.id_evento)} />
          ))}
        </ul>
      )}
    </Panel>
  )
}
