# Monitoramento de Fadiga — Frota Inteligente

Dashboard web (React + Vite + TypeScript) que consome a API REST local do sistema de detecção de fadiga de motoristas (YOLOv8n / Edge AI). Atualiza sozinho a cada 3 segundos. Por padrão exibe **somente dados reais**: se a API cair, avisa na tela e mantém os últimos dados reais. Dados simulados só aparecem se você ligar `VITE_USE_MOCK=true` (uso em demonstrações).

## Tecnologias
React 18 · Vite · TypeScript · Tailwind CSS 4 · Recharts (gráficos) · Lucide React (ícones) · write-excel-file (exportação para Excel)

## Pré-requisitos
Node.js 18 ou superior (`node -v`) e a API em `http://localhost:8000`. Sem a API o dashboard mostra "API Offline" (e só usa dados simulados se `VITE_USE_MOCK=true`).

## Instalação e execução
```bash
npm install
npm run dev
```
Abra `http://localhost:5173`. Outros scripts: `npm run build` (checa TypeScript e gera `dist/`) e `npm run preview`.

## Configuração da API
A URL fica na variável `VITE_API_URL` (arquivo `.env`, modelo em `.env.example`):
```env
VITE_API_URL=http://localhost:8000
VITE_USE_MOCK=false
```
`VITE_API_URL` é lida em um único lugar: `src/services/api.ts`. `VITE_USE_MOCK` (padrão `false`) controla o modo simulado, veja "Dados simulados" abaixo. Após alterar o `.env`, reinicie o `npm run dev`.

## Como conectar à API e CORS
No backend do TCC (`api/main.py`, FastAPI + PostgreSQL) o CORS já está liberado para `localhost` e `127.0.0.1` em qualquer porta, então nada precisa ser configurado. A API só mostra eventos depois de cadastrados no banco: rode `python api/seed.py` uma vez (eventos sintéticos para desenvolvimento) ou use o app de captura. A API agrupa o gráfico por hora em UTC; o dashboard converte esses rótulos para o fuso do navegador, então "Eventos por Hora" mostra o horário local. O dashboard marca com o selo SINTÉTICO (e um aviso no topo) qualquer evento de dispositivo `DEMO-*`.

Se for usar outra API, o navegador bloqueia chamadas de `localhost:5173` para `localhost:8000` se a API não permitir essa origem. Se aparecer erro de CORS no console (F12), há duas saídas:

1. **Liberar no backend** (exemplo FastAPI):
   ```python
   from fastapi.middleware.cors import CORSMiddleware
   app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"],
                      allow_methods=["GET"], allow_headers=["*"])
   ```
   Em outros frameworks, basta responder com o cabeçalho `Access-Control-Allow-Origin: http://localhost:5173`.
2. **Sem mexer no backend**: deixe `VITE_API_URL=` (vazio). O frontend chama `/api/...` na própria porta 5173 e o proxy do `vite.config.ts` repassa para `localhost:8000`.

## Dados simulados (mock) e API offline
A cada ciclo o hook `useFadigaData` tenta a API (timeout de 2,5 s). O que acontece se falhar (offline, timeout, erro HTTP ou JSON inválido) depende de `VITE_USE_MOCK`:

- **`false` (padrão, use nos testes reais):** nenhum dado é inventado. O cabeçalho mostra **API Offline**, a faixa avisa e a tela mantém os últimos dados reais recebidos (ou fica vazia se nunca conectou). Quando a API volta, a atualização retoma sozinha.
- **`true` (demonstração):** usa `src/mocks/data.ts`, mostra **API Offline**, o selo **Usando dados simulados** e a faixa **API Offline — exibindo dados simulados**. Quando a API volta, os dados reais retornam. Dados reais e simulados nunca aparecem juntos.

## Exportar para Excel
O botão verde **Exportar para Excel** (no cabeçalho) baixa um arquivo `fadiga-eventos_AAAA-MM-DD_HH-mm.xlsx` com 4 abas:

| Aba | Conteúdo |
|---|---|
| **Resumo** | Origem dos dados, data/hora da exportação, total de eventos, totais por nível e por tipo, quantidade de eventos sintéticos (`DEMO-*`) e um aviso quando a aba Eventos não traz todos os eventos |
| **Eventos** | Um evento por linha: ID, data/hora, dispositivo, tipo, nível, duração (s), confiabilidade (%), alerta emitido, FPS, latência e se é sintético. Campos que a API não enviou ficam em branco |
| **Por hora** | Os mesmos dados do gráfico "Eventos por Hora" (horário local) |
| **Por dispositivo** | Eventos por dispositivo (`por_dispositivo` da API; o gráfico da tela mostra por motorista) |

Como funciona:
- Ao clicar, o dashboard consulta a API de novo pedindo **até 500 eventos** (limite da API), para a planilha não ficar restrita aos 50 do feed. Os totais da aba Resumo sempre contam o banco inteiro.
- Se a API não responder nesse momento, exporta a última leitura real que estava na tela e a aba Resumo registra isso em "Origem dos dados".
- Em modo simulado (`VITE_USE_MOCK=true` com a API offline), o arquivo recebe o sufixo `_SIMULADO` e a aba Resumo avisa que os dados não devem ser usados como resultado.
- As datas usam o horário do computador de quem exporta. A biblioteca só é carregada no clique, então não pesa na abertura do dashboard.
- Código: `src/utils/exportarExcel.ts` (montagem das abas) e `src/components/ExportButton.tsx` (botão).

## Estrutura
```text
src/
├── components/   Panel, Header, StatCard, AlertFeed, AlertItem, TelemetryPanel,
│                 BarChartCard (usado nos 2 gráficos), FleetStatus (/api/v1/frota + mapa OpenStreetMap), ExportButton
├── hooks/        useFadigaData.ts — polling, modo simulado opcional e detecção de eventos novos
├── config.ts     VITE_USE_MOCK e a convenção de dispositivos sintéticos (DEMO-*)
├── services/     api.ts — único lugar com fetch
├── types/        api.ts — interfaces TypeScript da API
├── mocks/        data.ts — dados simulados com o mesmo formato da API
├── utils/        fadiga.ts — cores, rótulos e formatadores · exportarExcel.ts — monta o .xlsx
├── App.tsx · main.tsx · index.css
```

## Endpoints utilizados
- `GET /api/v1/eventos?limite=50` — feed e telemetria (a exportação para Excel usa `limite=500`)
- `GET /api/v1/metricas/resumo` — cards e gráficos (por hora e por motorista)
- `GET /api/v1/frota` — Status da Frota: veículo, viagem, motorista, último evento e última posição do GPS. O mapa é o embed do OpenStreetMap (precisa de internet); sem posição, mostra "sem GPS"

## Arquitetura resumida
`App` chama o hook `useFadigaData`, que usa o `service` (ou o `mock`, se `VITE_USE_MOCK=true`) e devolve `eventos`, `metricas`, `status`, `simulado`, `novos` e `ultimaAtualizacao`. O `App` só repassa esses dados para componentes de apresentação.

## Problemas comuns
| Sintoma | Solução |
|---|---|
| Sempre "API Offline" | Confirme a API em `localhost:8000/api/v1/metricas/resumo` no navegador |
| Erro de CORS no console | Veja a seção CORS acima |
| `.env` ignorado | Reinicie o `npm run dev` (variáveis só são lidas na inicialização) |
| `npm install` falha | Atualize o Node.js para 18+ |
| Erro `Failed to resolve import "write-excel-file"` após atualizar a pasta | Rode `npm install` de novo (a exportação para Excel adicionou uma dependência) |
| O botão Exportar não baixa nada | Veja se o navegador não bloqueou o download; o aviso "Não foi possível exportar" aparece ao lado do botão em caso de erro |
| Porta 5173 ocupada | O Vite sugere outra porta; libere-a no CORS do backend |
