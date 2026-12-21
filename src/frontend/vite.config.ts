import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

// No dev proxy: the React app calls the API at VITE_API_BASE_URL (see .env.example).
// In production the API is on another origin (DigitalOcean), so dev uses the same
// cross-origin setup and the backend allows the dev origin with CORS.
// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
})
