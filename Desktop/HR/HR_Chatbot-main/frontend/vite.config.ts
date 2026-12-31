import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    // In development, send API calls to the Flask backend (python app.py)
    proxy: {
      '/api': 'http://localhost:5000',
    },
  },
})
