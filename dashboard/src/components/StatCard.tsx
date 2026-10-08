import type { LucideIcon } from 'lucide-react'

interface Props {
  titulo: string
  valor: number
  Icon: LucideIcon
  cor: string // classes de texto, ex.: "text-red-400"
}

export default function StatCard({ titulo, valor, Icon, cor }: Props) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900 p-4">
      <div className="flex items-center justify-between text-sm text-slate-400">
        {titulo}
        <Icon className={`h-5 w-5 ${cor}`} />
      </div>
      <p className={`mt-2 text-3xl font-bold ${cor}`}>{valor}</p>
    </div>
  )
}
