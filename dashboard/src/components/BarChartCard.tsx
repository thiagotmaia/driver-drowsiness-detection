import type { LucideIcon } from 'lucide-react'
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts'
import Panel from './Panel'

interface Props {
  titulo: string
  Icon: LucideIcon
  dados: { [chave: string]: string | number }[]
  chaveX: string // "hora" ou "id_dispositivo"
  cor: string
}

/** Gráfico de barras genérico: usado para "Eventos por Hora" e "Eventos por Dispositivo". */
export default function BarChartCard({ titulo, Icon, dados, chaveX, cor }: Props) {
  return (
    <Panel titulo={titulo} Icon={Icon}>
      {dados.length === 0 ? (
        <p className="py-16 text-center text-slate-400">Sem dados para exibir</p>
      ) : (
        <div className="h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={dados}>
              <CartesianGrid strokeDasharray="3 3" stroke="#334155" />
              <XAxis dataKey={chaveX} stroke="#94a3b8" fontSize={12} />
              <YAxis dataKey="total" allowDecimals={false} stroke="#94a3b8" fontSize={12} />
              <Tooltip
                contentStyle={{ background: '#0f172a', border: '1px solid #334155', borderRadius: 8 }}
                cursor={{ fill: 'rgba(148,163,184,0.1)' }}
              />
              {/* sem animação: o gráfico é redesenhado a cada 3 s */}
              <Bar dataKey="total" fill={cor} radius={[4, 4, 0, 0]} isAnimationActive={false} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      )}
    </Panel>
  )
}
