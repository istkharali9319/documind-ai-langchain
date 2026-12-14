import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// The dev server forwards every /api/* request to FastAPI on port 8010,
// so the React code can just call fetch('/api/...').
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5190,
    strictPort: true,
    proxy: {
      '/api': 'http://localhost:8010',
    },
  },
})
