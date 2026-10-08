import { FileSpreadsheet, Loader2 } from 'lucide-react'
import { useState } from 'react'
import { buscarDashboard } from '../services/api'
import type { DashboardData } from '../types/api'
import { exportarExcel, type OrigemDados } from '../utils/exportarExcel'

const LIMITE_EXPORTACAO = 500 // máximo de eventos que a API entrega por consulta

interface Props {
  dados: DashboardData | null // o que está na tela agora
  simulado: boolean
}

/**
 * Exporta para Excel. Com a API no ar, busca os eventos de novo (até 500) para a planilha
 * não ficar limitada aos 50 do feed. Se a API não responder, usa o que está na tela e avisa na planilha.
 */
export default function ExportButton({ dados, simulado }: Props) {
  const [exportando, setExportando] = useState(false)
  const [erro, setErro] = useState(false)

  async function exportar() {
    if (!dados) return
    setExportando(true)
    setErro(false)
    try {
      let fonte = dados
      let origem: OrigemDados = simulado ? 'simulado' : 'ultima-leitura'
      if (!simulado) {
        try {
          fonte = await buscarDashboard(LIMITE_EXPORTACAO)
          origem = 'api'
        } catch {
          // API fora do ar: exporta a última leitura real que já está na tela
        }
      }
      await exportarExcel(fonte, origem)
    } catch {
      setErro(true)
      setTimeout(() => setErro(false), 5000)
    } finally {
      setExportando(false)
    }
  }

  return (
    <div className="flex items-center gap-2">
      {erro && <span className="text-xs text-red-300">Não foi possível exportar</span>}
      <button
        type="button"
        onClick={exportar}
        disabled={!dados || exportando}
        aria-busy={exportando}
        className="flex items-center gap-2 rounded-lg bg-emerald-600 px-3 py-1.5 text-sm font-medium text-white transition hover:bg-emerald-500 disabled:cursor-not-allowed disabled:opacity-50"
      >
        {exportando ? <Loader2 className="h-4 w-4 animate-spin" /> : <FileSpreadsheet className="h-4 w-4" />}
        Exportar para Excel
      </button>
    </div>
  )
}
