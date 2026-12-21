import { useEffect, useState } from 'react'

// What the Django health endpoint returns (see src/backend/core/views.py).
type Health = {
  status: string
  version: string
  database: string
}

// The API is on another origin (localhost:8000 in dev, DigitalOcean in production).
// Trailing slash removed so "http://host/" + "/api/..." does not become "//api/...".
const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL ?? '').replace(/\/$/, '')

function App() {
  const [health, setHealth] = useState<Health | null>(null)
  const [error, setError] = useState<string | null>(
    API_BASE_URL ? null : 'VITE_API_BASE_URL is not set (see src/frontend/.env.example)',
  )

  useEffect(() => {
    if (!API_BASE_URL) return
    fetch(`${API_BASE_URL}/api/v1/health/`)
      .then(async (response) => {
        const body = (await response.json()) as Health
        setHealth(body)
      })
      .catch((err: unknown) => {
        setError(err instanceof Error ? err.message : 'Unknown error')
      })
  }, [])

  return (
    <main>
      <h1>Savdo markazi</h1>
      <p>Stage 1: React frontend ↔ Django API connection check.</p>

      {error && <p role="alert">API unreachable: {error}</p>}
      {!error && !health && <p>Checking API…</p>}
      {health && (
        <dl>
          <dt>Status</dt>
          <dd>{health.status}</dd>
          <dt>Version</dt>
          <dd>{health.version}</dd>
          <dt>Database</dt>
          <dd>{health.database}</dd>
        </dl>
      )}
    </main>
  )
}

export default App
