# Roteiro para apresentação

**1. Arquitetura.** Três camadas: *dados* (`services/api.ts` e `mocks/data.ts`), *lógica* (`hooks/useFadigaData.ts`) e *visual* (`components/`). O `App.tsx` junta tudo. Cada camada só conversa com a vizinha, então dá para trocar o mock pela API sem mexer na interface.

**2. Como o frontend chama a API.** Só o `services/api.ts` usa `fetch`. A função `buscarDashboard()` dispara os dois endpoints ao mesmo tempo (`Promise.all`) e devolve `{ eventos, metricas }`. A URL vem de `VITE_API_URL`.

**3. Atualização a cada 3 s.** O hook roda um ciclo: busca os dados → atualiza o estado → espera 3 s (`setTimeout`) → repete. Como é *estado do React*, só os componentes afetados são redesenhados; a página não recarrega. Ao fechar a página o ciclo é cancelado (`return` do `useEffect`).

**4. Detecção de evento novo.** O hook guarda os `id_evento` da última atualização. Na seguinte, o que não estava na lista é "novo". Esses IDs vão para o conjunto `novos` por 6 s; nesse tempo o `AlertItem` mostra o selo NOVO, o anel azul e um flash discreto (`animate-novo`).

**5. Dados simulados (mock).** Se o `fetch` falhar ou passar de 2,5 s, o `catch` decide pela variável `VITE_USE_MOCK`. Em `false` (padrão), nada é inventado: a tela avisa "API Offline" e mantém os últimos dados reais. Em `true` (demonstração), chama `buscarDashboardMock()`, que tem o mesmo formato da API (os mesmos `types`), calcula as métricas a partir dos próprios eventos e de vez em quando "gera" um evento novo para demonstrar o destaque.

**6. Gráficos.** `metricas.por_hora` e `metricas.por_dispositivo` entram como `dados` no `BarChartCard` (Recharts). Cada um define só qual campo é o eixo X (`hora` ou `id_dispositivo`); o eixo Y é sempre `total`. Quando o estado muda a cada 3 s, os gráficos se redesenham sozinhos.

**7. API offline.** O dashboard nunca quebra: o erro é capturado no hook e o status vira `offline`. O `Header` mostra 🔴 API Offline e o `App` exibe uma faixa de aviso. Com `VITE_USE_MOCK=true` aparece também 🟡 "Usando dados simulados" e a faixa "API Offline — exibindo dados simulados"; com `false`, a faixa diz que nenhum dado simulado é exibido. Sem eventos, o feed mostra "Nenhum evento de fadiga registrado."; na primeira requisição aparece um skeleton.

**8. Pastas.** `components/` = telas e peças visuais · `hooks/` = lógica de polling · `services/` = comunicação com a API · `types/` = formato dos dados (TypeScript) · `mocks/` = dados simulados · `utils/` = cores, rótulos e formatação.

**9. Exportar para Excel.** O botão do cabeçalho (`ExportButton`) busca de novo os dados na API, agora com `limite=500`, e entrega ao `utils/exportarExcel.ts`, que monta 4 abas (Resumo, Eventos, Por hora, Por dispositivo) e gera o `.xlsx` no próprio navegador, sem passar por servidor. A biblioteca `write-excel-file` só é baixada no clique (`import()` dinâmico). Se a API falhar na hora, exporta a última leitura real da tela e a aba Resumo registra a origem; dados simulados saem com o sufixo `_SIMULADO`. O Excel guarda datas sem fuso, então o código desloca o horário para o do computador de quem exporta, senão a planilha mostraria o horário de Greenwich.

**10. Real × mockup.**
| Parte | Origem |
|---|---|
| Cards, gráficos, feed, telemetria | **Real** (API). Mock só se `VITE_USE_MOCK=true` e a API estiver offline |
| Eventos de dispositivos `DEMO-*` (do `seed.py`) | **Sintéticos**: o dashboard os marca com o selo SINTÉTICO e um aviso |
| Tabela "Status da Frota" | **Mockup**: dispositivos vêm da API, mas o status (Operacional/Atenção/Alerta) é só derivado do nível do último evento |
| Dados com a API offline e `VITE_USE_MOCK=true` | **Simulados** (sinalizado na tela) |
| Planilha exportada | **Real** (API); a aba Resumo informa a origem e marca os eventos `DEMO-*` |
