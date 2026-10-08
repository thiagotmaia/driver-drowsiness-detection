import { Activity, AlertOctagon, AlertTriangle, BarChart3, CheckCircle2, Cpu, WifiOff } from 'lucide-react'
import AlertFeed from './components/AlertFeed'
import BarChartCard from './components/BarChartCard'
import ExportButton from './components/ExportButton'
import FleetStatus from './components/FleetStatus'
import Header from './components/Header'
import StatCard from './components/StatCard'
import TelemetryPanel from './components/TelemetryPanel'
import { ehSintetico } from './config'
import { useFadigaData } from './hooks/useFadigaData'

function Carregando() {
  return (
    <div className="animate-pulse space-y-6" aria-label="Carregando dados">
      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        {[0, 1, 2, 3].map((i) => <div key={i} className="h-24 rounded-xl bg-slate-800" />)}
      </div>
      <div className="h-96 rounded-xl bg-slate-800" />
    </div>
  )
}

function Aviso({ Icon, children }: { Icon: typeof WifiOff; children: string }) {
  return (
    <div role="alert" className="flex items-center gap-2 rounded-lg border border-amber-500/40 bg-amber-500/10 px-4 py-3 text-amber-200">
      <Icon className="h-5 w-5 shrink-0" />
      {children}
    </div>
  )
}

export default function App() {
  const { eventos, metricas, status, simulado, novos, ultimaAtualizacao } = useFadigaData()

  const textoOffline = simulado
    ? 'API Offline — exibindo dados simulados'
    : metricas
      ? 'API Offline — exibindo os últimos dados reais recebidos (nenhum dado simulado)'
      : 'API Offline — aguardando o backend (nenhum dado simulado é exibido)'
  const temSintetico = !simulado && !!metricas?.por_dispositivo.some((d) => ehSintetico(d.id_dispositivo))

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <Header
        status={status}
        simulado={simulado}
        ultimaAtualizacao={ultimaAtualizacao}
        acao={<ExportButton dados={metricas ? { eventos, metricas } : null} simulado={simulado} />}
      />
      <main className="mx-auto max-w-7xl space-y-6 p-4 lg:p-6">
        {status === 'offline' && <Aviso Icon={WifiOff}>{textoOffline}</Aviso>}
        {temSintetico && (
          <Aviso Icon={AlertTriangle}>
            Atenção: o banco contém eventos de dispositivos DEMO-* (dados sintéticos). Não use esses dados como resultado do TCC.
          </Aviso>
        )}

        {!metricas ? (
          status === 'offline' ? null : <Carregando />
        ) : (
          <>
            <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
              <StatCard titulo="Total de eventos" valor={metricas.total} Icon={Activity} cor="text-sky-400" />
              <StatCard titulo="Fadiga baixa" valor={metricas.por_nivel.baixo ?? 0} Icon={CheckCircle2} cor="text-emerald-400" />
              <StatCard titulo="Fadiga média" valor={metricas.por_nivel.medio ?? 0} Icon={AlertTriangle} cor="text-amber-400" />
              <StatCard titulo="Fadiga alta" valor={metricas.por_nivel.alto ?? 0} Icon={AlertOctagon} cor="text-red-400" />
            </div>

            <div className="grid gap-6 lg:grid-cols-3">
              <AlertFeed eventos={eventos} novos={novos} />
              <TelemetryPanel evento={eventos[0]} />
            </div>

            <div className="grid gap-6 md:grid-cols-2">
              <BarChartCard titulo="Eventos por Hora" Icon={BarChart3} dados={metricas.por_hora} chaveX="hora" cor="#38bdf8" />
              <BarChartCard titulo="Eventos por Dispositivo" Icon={Cpu} dados={metricas.por_dispositivo} chaveX="id_dispositivo" cor="#a78bfa" />
            </div>

            <FleetStatus eventos={eventos} metricas={metricas} />
          </>
        )}
      </main>
    </div>
  )
}
