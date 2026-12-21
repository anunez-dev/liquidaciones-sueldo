import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      '/liquidaciones': 'http://127.0.0.1:8000',
      '/empresas': 'http://127.0.0.1:8000',
      '/trabajadores': 'http://127.0.0.1:8000',
    },
  },
})
