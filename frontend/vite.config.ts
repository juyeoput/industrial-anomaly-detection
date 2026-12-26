import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react()],
  server: {
    // forward API calls to Spring so we don't need CORS in development
    proxy: { '/api': 'http://localhost:8080' },
  },
})
