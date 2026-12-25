/// <reference types="vite/client" />

// Variables that the frontend reads at build time (see src/frontend/.env.example).
// They are public: Vite puts them into the browser bundle.
interface ImportMetaEnv {
  readonly VITE_API_BASE_URL: string
  readonly VITE_TELEGRAM_BOT_USERNAME?: string
}

interface ImportMeta {
  readonly env: ImportMetaEnv
}
