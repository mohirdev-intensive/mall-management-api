# Deploy and rollback

> Status: written on 2026-12-22, **not executed yet**. Steps marked (ASSUMPTION) need a choice
> from the developer (OPEN_QUESTIONS #21, real hosting and cost).

## What runs where
- Frontend: Netlify, base directory `src/frontend`, build `npm run build`, publish `dist`.
  Set `VITE_API_BASE_URL` in the Netlify dashboard to the API address (public value).
- Backend: DigitalOcean server with Docker: `docker compose up -d --build` in the repo root.
  Services: `web` (gunicorn), `db` (PostgreSQL 18), `redis` (job queue, no published port), `worker` (Celery).
- Telegram bot: compose service `bot` (long polling), started by `docker compose up -d` with the rest. Only one process may poll a token: do not run it locally and on the server with the same token at once. Check with `docker compose logs bot` for `Run polling for bot`. Webhook mode on the server is not built yet.

## Secrets (never in git)
Put these in `src/backend/.env` on the server, or in the server environment. Names only:
`DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS`,
`DJANGO_CORS_ALLOWED_ORIGINS` (the Netlify address), `POSTGRES_DB`, `POSTGRES_USER`,
`POSTGRES_PASSWORD`, `REDIS_PASSWORD`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_BOT_USERNAME`, `DJANGO_EMAIL_BACKEND`
(an SMTP backend, to choose), `DJANGO_DEFAULT_FROM_EMAIL`, `DJANGO_FRONTEND_URL` (the Netlify address).
HTTPS: `DJANGO_BEHIND_PROXY=1`, `DJANGO_SECURE_SSL_REDIRECT=1`, `DJANGO_HSTS_SECONDS=31536000`
(set these only after HTTPS works).

## Deploy
1. On the server: `git fetch --tags && git checkout v<X.Y.Z>` (the tag to release).
2. `docker compose up -d --build`
3. Check: `curl -s https://<api-host>/api/v1/health/` must return 200 and the version.
4. Check the site: open the Netlify address, the catalog must load shops from the API.

## Rollback (last known good version)
1. `git checkout v<previous>` on the server.
2. `docker compose up -d --build`
3. Check the health endpoint again.
Database migrations are forward-only in this project. If a release added a migration, restore
the database from a backup first (ASSUMPTION: backups are set up on the server; to confirm).

## Uploaded files
Floor maps, shop photos and banners are stored in `src/backend/media` (Docker volume needed:
add it to `docker-compose.yml` before going live). Production must serve `media/` through the
reverse proxy; the Django development server does not do this safely.
