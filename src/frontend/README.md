# Savdo markazi — frontend

React 19 + Vite + TypeScript. Mehmon va xaridor sayti (dizayn: Figma, variant D).

```bash
# 1) loyiha ildizida backend
docker compose up -d
# 2) shu papkada
cp .env.example .env.local      # VITE_API_BASE_URL=http://localhost:8000
npm ci
npm run dev                     # http://localhost:5173
npm run build && npm run lint
```

Brauzerda `localhost` ishlating (`127.0.0.1` emas): aks holda refresh cookie yuborilmaydi.

## Tuzilish

- `src/lib/` — API klient, auth, savat, til (4 til), format.
- `src/components/` — umumiy bloklar (header, kartalar, fikrlar, xarita).
- `src/pages/` — sahifalar.
