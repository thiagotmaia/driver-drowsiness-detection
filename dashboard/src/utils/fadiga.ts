import { Annoyed, EyeOff, ScanFace, type LucideIcon } from 'lucide-react'
import type { EventoTipo, NivelFadiga } from '../types/api'

export const NIVEL: Record<NivelFadiga, { label: string; badge: string; borda: string }> = {
  baixo: { label: 'Baixo', badge: 'bg-emerald-500/15 text-emerald-300 ring-emerald-500/30', borda: 'border-l-emerald-500' },
  medio: { label: 'Médio', badge: 'bg-amber-500/15 text-amber-300 ring-amber-500/30', borda: 'border-l-amber-500' },
  alto: { label: 'Alto', badge: 'bg-red-500/15 text-red-300 ring-red-500/30', borda: 'border-l-red-500' },
}

export const TIPO: Record<EventoTipo, { label: string; Icon: LucideIcon }> = {
  FADIGA_OLHOS_FECHADOS: { label: 'Olhos fechados', Icon: EyeOff },
  FADIGA_BOCEJO: { label: 'Bocejo', Icon: Annoyed },
  FADIGA_CABECA_INCLINADA: { label: 'Cabeça inclinada', Icon: ScanFace },
}

export const formatarHora = (iso: string) =>
  new Date(iso).toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit', second: '2-digit' })

export const formatarDuracao = (ms: number) => `${(ms / 1000).toFixed(1)} s`
