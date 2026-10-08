// Modo simulado: só liga com VITE_USE_MOCK=true no .env.
// Por padrão o dashboard NUNCA usa dados simulados: se a API cair, ele avisa e espera.
export const USAR_MOCK = import.meta.env.VITE_USE_MOCK === 'true'

// Convenção do backend do TCC: api/seed.py cadastra dispositivos DEMO-* com eventos sintéticos.
export const ehSintetico = (idDispositivo: string) => idDispositivo.startsWith('DEMO-')
