import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'

export default defineConfig({
  plugins: [react(), tailwindcss()],
  server: {
    port: 5173,
    // Alternativa ao CORS: com VITE_API_URL vazio, as chamadas /api/... passam por este proxy.
    proxy: { '/api': 'http://localhost:8000' },
  },
})
