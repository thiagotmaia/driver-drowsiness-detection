import type { LucideIcon } from 'lucide-react'
import type { ReactNode } from 'react'

interface Props {
  titulo: string
  Icon: LucideIcon
  className?: string
  children: ReactNode
}

/** Moldura padrão (título + ícone) reutilizada por todas as seções. */
export default function Panel({ titulo, Icon, className = '', children }: Props) {
  return (
    <section className={`rounded-xl border border-slate-800 bg-slate-900 p-4 ${className}`}>
      <h2 className="mb-3 flex items-center gap-2 text-sm font-semibold uppercase tracking-wide text-slate-300">
        <Icon className="h-4 w-4 text-sky-400" />
        {titulo}
      </h2>
      {children}
    </section>
  )
}
