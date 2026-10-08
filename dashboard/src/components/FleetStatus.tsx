import { Truck } from 'lucide-react'
import type { Evento, Metricas, NivelFadiga } from '../types/api'
import { NIVEL, TIPO, formatarHora } from '../utils/fadiga'
import Panel from './Panel'

/*
 * MOCKUP: não existe endpoint real de status da frota.
 * A lista de dispositivos vem dos eventos/métricas da API, mas o "Status"
 * é apenas derivado do nível do último evento (alto → Alerta, médio → Atenção).
 */
const STATUS_MOCK: Record<NivelFadiga, { texto: string; ponto: string }> = {
  baixo: { texto: 'Operacional', ponto: 'bg-emerald-400' },
  medio: { texto: 'Atenção', ponto: 'bg-amber-400' },
  alto: { texto: 'Alerta', ponto: 'bg-red-500' },
}

export default function FleetStatus({ eventos, metricas }: { eventos: Evento[]; metricas: Metricas }) {
  const ids = new Set([...eventos.map((e) => e.id_dispositivo), ...metricas.por_dispositivo.map((d) => d.id_dispositivo)])
  const linhas = [...ids].sort().map((id) => ({ id, ultimo: eventos.find((e) => e.id_dispositivo === id) })) // eventos já vêm do mais novo ao mais antigo

  return (
    <Panel titulo="Status da Frota (Mockup)" Icon={Truck}>
      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="text-xs uppercase text-slate-400">
            <tr>
              {['Dispositivo', 'Último evento', 'Horário', 'Nível', 'Status'].map((c) => (
                <th key={c} className="px-3 py-2 font-medium">{c}</th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800">
            {linhas.map(({ id, ultimo }) => {
              const status = STATUS_MOCK[ultimo?.nivel_fadiga ?? 'baixo']
              return (
                <tr key={id}>
                  <td className="px-3 py-2 font-medium">{id}</td>
                  <td className="px-3 py-2">{ultimo ? TIPO[ultimo.evento_tipo].label : '—'}</td>
                  <td className="px-3 py-2">{ultimo ? formatarHora(ultimo.timestamp) : '—'}</td>
                  <td className="px-3 py-2">
                    {ultimo ? (
                      <span className={`rounded-full px-2.5 py-0.5 text-xs ring-1 ${NIVEL[ultimo.nivel_fadiga].badge}`}>
                        {NIVEL[ultimo.nivel_fadiga].label}
                      </span>
                    ) : '—'}
                  </td>
                  <td className="px-3 py-2">
                    <span className="flex items-center gap-2">
                      <span className={`h-2.5 w-2.5 rounded-full ${status.ponto}`} />
                      {status.texto}
                    </span>
                  </td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
    </Panel>
  )
}
