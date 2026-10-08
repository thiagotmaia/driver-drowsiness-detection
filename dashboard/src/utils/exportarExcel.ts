import type { SheetData } from 'write-excel-file/browser'
import { ehSintetico } from '../config'
import type { DashboardData } from '../types/api'
import { NIVEL, TIPO } from './fadiga'

/** De onde vieram os números da planilha (aparece na aba Resumo). */
export type OrigemDados = 'api' | 'ultima-leitura' | 'simulado'

const TEXTO_ORIGEM: Record<OrigemDados, string> = {
  api: 'API real (lida no momento da exportação)',
  'ultima-leitura': 'Última leitura real da API (a API não respondeu na exportação)',
  simulado: 'DADOS SIMULADOS (não usar como resultado)',
}

interface Planilha {
  sheet: string
  data: SheetData
  columns: { width: number }[]
  stickyRowsCount?: number
}

const FORMATO_DATA = 'dd/mm/yyyy hh:mm:ss'

/**
 * O Excel guarda datas sem fuso horário, e a biblioteca grava o instante em UTC.
 * Sem este ajuste a planilha mostraria o horário de Greenwich (3 h a mais que Brasília).
 * Aqui deslocamos o instante para que o "relógio" gravado seja o do computador de quem exporta.
 */
const comoHorarioLocal = (data: Date) => new Date(data.getTime() - data.getTimezoneOffset() * 60_000)

const cabecalho = (...titulos: string[]) => titulos.map((value) => ({ value, fontWeight: 'bold' as const }))
const simNao = (valor: boolean) => (valor ? 'Sim' : 'Não')
const numero = (valor: number | null, format: string) => (valor === null ? null : { value: valor, format })

/** Monta as 4 abas: Resumo, Eventos, Por hora e Por dispositivo. Função pura, fácil de testar. */
export function montarPlanilhas({ eventos, metricas }: DashboardData, origem: OrigemDados, geradoEm: Date): Planilha[] {
  const sinteticos = metricas.por_dispositivo
    .filter((d) => ehSintetico(d.id_dispositivo))
    .reduce((soma, d) => soma + d.total, 0)

  const resumo: SheetData = [
    cabecalho('Indicador', 'Valor'),
    ['Origem dos dados', TEXTO_ORIGEM[origem]],
    ['Gerado em', { value: comoHorarioLocal(geradoEm), type: Date, format: FORMATO_DATA }],
    ['Total de eventos (todo o banco)', metricas.total],
    ['Eventos incluídos na aba Eventos', eventos.length],
    ['Fadiga baixa', metricas.por_nivel.baixo ?? 0],
    ['Fadiga média', metricas.por_nivel.medio ?? 0],
    ['Fadiga alta', metricas.por_nivel.alto ?? 0],
    [TIPO.FADIGA_OLHOS_FECHADOS.label, metricas.por_tipo.FADIGA_OLHOS_FECHADOS ?? 0],
    [TIPO.FADIGA_BOCEJO.label, metricas.por_tipo.FADIGA_BOCEJO ?? 0],
    [TIPO.FADIGA_CABECA_INCLINADA.label, metricas.por_tipo.FADIGA_CABECA_INCLINADA ?? 0],
    ['Eventos de dispositivos sintéticos (DEMO-*)', sinteticos],
  ]
  if (eventos.length < metricas.total) {
    resumo.push(['Aviso', 'A aba Eventos traz apenas os eventos mais recentes; os totais consideram todos os eventos.'])
  }

  const linhasEventos: SheetData = [
    cabecalho(
      'ID', 'Data/hora', 'Dispositivo', 'Tipo de evento', 'Nível de fadiga', 'Duração (s)',
      'Confiabilidade', 'Alerta emitido', 'FPS operacional', 'Latência de inferência (ms)', 'Sintético (DEMO-*)',
    ),
    ...eventos.map((e) => [
      e.id_evento,
      { value: comoHorarioLocal(new Date(e.timestamp)), type: Date, format: FORMATO_DATA },
      e.id_dispositivo,
      TIPO[e.evento_tipo].label,
      NIVEL[e.nivel_fadiga].label,
      { value: +(e.duracao_ms / 1000).toFixed(3), format: '0.0' },
      numero(e.confiabilidade_modelo, '0%'),
      simNao(e.alerta_emitido),
      numero(e.telemetria.fps_operacional, '0.0'),
      numero(e.telemetria.latencia_inferencia_ms, '0.0'),
      simNao(ehSintetico(e.id_dispositivo)),
    ]),
  ]

  return [
    { sheet: 'Resumo', data: resumo, columns: [{ width: 42 }, { width: 62 }] },
    {
      sheet: 'Eventos',
      data: linhasEventos,
      columns: [8, 20, 18, 18, 16, 12, 15, 15, 16, 26, 18].map((width) => ({ width })),
      stickyRowsCount: 1,
    },
    {
      sheet: 'Por hora',
      data: [cabecalho('Hora (horário local)', 'Total de eventos'), ...metricas.por_hora.map((h) => [`${h.hora}h`, h.total])],
      columns: [22, 18].map((width) => ({ width })),
    },
    {
      sheet: 'Por dispositivo',
      data: [
        cabecalho('Dispositivo', 'Total de eventos', 'Sintético (DEMO-*)'),
        ...metricas.por_dispositivo.map((d) => [d.id_dispositivo, d.total, simNao(ehSintetico(d.id_dispositivo))]),
      ],
      columns: [22, 18, 20].map((width) => ({ width })),
    },
  ]
}

export function nomeArquivo(data: Date, origem: OrigemDados): string {
  const dois = (n: number) => String(n).padStart(2, '0')
  const carimbo = `${data.getFullYear()}-${dois(data.getMonth() + 1)}-${dois(data.getDate())}_${dois(data.getHours())}-${dois(data.getMinutes())}`
  return `fadiga-eventos_${carimbo}${origem === 'simulado' ? '_SIMULADO' : ''}.xlsx`
}

/** Gera o .xlsx e abre a janela "Salvar como" do navegador. A biblioteca só é carregada quando o botão é clicado. */
export async function exportarExcel(dados: DashboardData, origem: OrigemDados): Promise<void> {
  const { default: writeExcelFile } = await import('write-excel-file/browser')
  const agora = new Date()
  await writeExcelFile(montarPlanilhas(dados, origem, agora)).toFile(nomeArquivo(agora, origem))
}
