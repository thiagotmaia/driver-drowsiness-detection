import { MapPin, Truck } from 'lucide-react'
import type { FrotaItem } from '../types/api'
import { NIVEL, TIPO, formatarHora } from '../utils/fadiga'
import Panel from './Panel'

// Mapa embutido do OpenStreetMap (iframe): um pin por mapa, sem biblioteca extra.
// ponytail: só o 1º veículo com posição aparece no mapa; os outros têm link. Leaflet se a frota crescer.
const D = 0.004 // meia largura da área do mapa, em graus (~400 m)
const urlMapa = (lat: number, lon: number) =>
  `https://www.openstreetmap.org/export/embed.html?bbox=${lon - D},${lat - D},${lon + D},${lat + D}&layer=mapnik&marker=${lat},${lon}`
const urlLink = (lat: number, lon: number) => `https://www.openstreetmap.org/?mlat=${lat}&mlon=${lon}#map=17/${lat}/${lon}`

/** Status da Frota (TCI, Tabela 6) com dados reais de GET /api/v1/frota: veículo, viagem, motorista, último evento e GPS. */
export default function FleetStatus({ frota }: { frota: FrotaItem[] }) {
  const comPosicao = frota.find((v) => v.ultima_posicao)

  return (
    <Panel titulo="Status da Frota" Icon={Truck}>
      {frota.length === 0 ? (
        <p className="py-8 text-center text-slate-400">Nenhum veículo cadastrado</p>
      ) : (
        <div className="grid gap-4 lg:grid-cols-2">
          <div className="overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="text-xs uppercase text-slate-400">
                <tr>
                  {['Veículo', 'Motorista', 'Último evento', 'Nível', 'Posição (GPS)'].map((c) => (
                    <th key={c} className="px-3 py-2 font-medium">{c}</th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800">
                {frota.map((v) => (
                  <tr key={v.id_veiculo}>
                    <td className="px-3 py-2">
                      <span className="font-medium">{v.placa}</span>
                      <span className="block text-xs text-slate-400">{v.prefixo}{v.em_viagem ? ' · em viagem' : ' · sem viagem'}</span>
                    </td>
                    <td className="px-3 py-2">{v.motorista ?? '—'}</td>
                    <td className="px-3 py-2">
                      {v.ultimo_evento ? (
                        <>
                          {TIPO[v.ultimo_evento.evento_tipo].label}
                          <span className="block text-xs text-slate-400">{formatarHora(v.ultimo_evento.timestamp)}</span>
                        </>
                      ) : '—'}
                    </td>
                    <td className="px-3 py-2">
                      {v.ultimo_evento ? (
                        <span className={`rounded-full px-2.5 py-0.5 text-xs ring-1 ${NIVEL[v.ultimo_evento.nivel_fadiga].badge}`}>
                          {NIVEL[v.ultimo_evento.nivel_fadiga].label}
                        </span>
                      ) : '—'}
                    </td>
                    <td className="px-3 py-2">
                      {v.ultima_posicao ? (
                        <a
                          className="flex items-center gap-1 text-sky-400 hover:underline"
                          href={urlLink(v.ultima_posicao.latitude, v.ultima_posicao.longitude)}
                          target="_blank"
                          rel="noreferrer"
                        >
                          <MapPin className="h-3.5 w-3.5" />
                          {formatarHora(v.ultima_posicao.timestamp)}
                        </a>
                      ) : (
                        <span className="text-slate-400">sem GPS</span>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          {comPosicao?.ultima_posicao ? (
            <figure>
              <iframe
                title={`Última posição de ${comPosicao.placa}`}
                className="h-64 w-full rounded-lg border border-slate-800"
                src={urlMapa(comPosicao.ultima_posicao.latitude, comPosicao.ultima_posicao.longitude)}
                loading="lazy"
              />
              <figcaption className="mt-1 text-xs text-slate-400">
                {comPosicao.placa}: última posição recebida às {formatarHora(comPosicao.ultima_posicao.timestamp)} (enviada com o
                evento de fadiga; não é rastreamento contínuo). Mapa © OpenStreetMap.
              </figcaption>
            </figure>
          ) : (
            <p className="flex items-center justify-center rounded-lg border border-dashed border-slate-800 p-8 text-center text-sm text-slate-400">
              Nenhuma posição de GPS recebida ainda: a posição chega junto com o evento de fadiga quando o NEO-6M tem fix.
            </p>
          )}
        </div>
      )}
    </Panel>
  )
}
