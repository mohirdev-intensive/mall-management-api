# Deploy and rollback

> Status: written on 2026-12-22, **not executed yet**. Steps marked (ASSUMPTION) need a choice
> from the developer (OPEN_QUESTIONS #21, real hosting and cost).

## What runs where
- Frontend: Netlify, base directory `src/frontend`, build `npm run build`, publish `dist`.
  Set `VITE_API_BASE_URL` in the Netlify dashboard to the API address (public value).
- Backend: DigitalOcean server with Docker: `docker compose up -d --build` in the repo root.
  Services: `web` (gunicorn), `db` (PostgreSQL 18), `redis` (job queue, no published port), `worker` (Celery).
- Telegram bot: compose service `bot` (long polling), started by `docker compose up -d` with the rest. Only one process may poll a token: do not run it locally and on the server with the same token at once. Check with `docker compose logs bot` for `Run polling for bot`. On the server use webhook mode, see "Telegram bot on the server" below.

## Before the first deploy (state on 2026-12-26, version 0.20.0)

- [ ] The code is on branch `feat/frontend` and **not pushed**. Push, merge into `main`, then tag.
- [ ] `docker-compose.yml` publishes PostgreSQL (`5433`) and the API (`8000`) on every interface. Docker
      bypasses `ufw`, so on a public server bind them to `127.0.0.1` (or remove the `db` port) first.
- [ ] Set up the reverse proxy: HTTPS, API, `media/` from the volume with a CORS header (see "Uploaded files"), request bodies up to 60 MB, the webhook path.
- [ ] Netlify: `VITE_API_BASE_URL` and `VITE_TELEGRAM_BOT_USERNAME` (username only, never the token).
- [ ] Server `.env`: `DJANGO_FRONTEND_URL` with `https://` (the bot's site buttons appear only then), SMTP values,
      `TELEGRAM_CHANNEL_ID`, a new `DJANGO_SECRET_KEY` and new database and Redis passwords.
- [ ] Stop the local bot before the server's bot starts (one process per token).
- [ ] Independent review (`/code-review`) of auth, bot and public endpoints.
- [ ] Do not run `seed_demo` on a real site. Enter the mall's phone as `+998...`.
- Migrations up to `0015` run by themselves when `web` starts.

## Secrets (never in git)
Put these in `src/backend/.env` on the server, or in the server environment. Names only:
`DJANGO_SECRET_KEY`, `DJANGO_DEBUG=0`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_CSRF_TRUSTED_ORIGINS`,
`DJANGO_CORS_ALLOWED_ORIGINS` (the Netlify address), `POSTGRES_DB`, `POSTGRES_USER`,
`POSTGRES_PASSWORD`, `REDIS_PASSWORD`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_BOT_USERNAME`, `DJANGO_EMAIL_BACKEND`
(`django.core.mail.backends.smtp.EmailBackend`), `DJANGO_EMAIL_HOST`,
`DJANGO_EMAIL_PORT`, `DJANGO_EMAIL_HOST_USER`, `DJANGO_EMAIL_HOST_PASSWORD`, `DJANGO_EMAIL_USE_SSL`, `DJANGO_DEFAULT_FROM_EMAIL`, `DJANGO_FRONTEND_URL` (the Netlify address).
HTTPS: `DJANGO_BEHIND_PROXY=1`, `DJANGO_SECURE_SSL_REDIRECT=1`, `DJANGO_HSTS_SECONDS=31536000`
(set these only after HTTPS works).

## Branches: what reaches the server
`feature branch -> pull request -> main -> pull request -> prod`. The server and Netlify (production
branch) use `prod` only. CI runs the tests on both pull requests, and the job "Only main may go to
prod" fails for any other source.

GitHub settings (Settings -> Rules -> Rulesets -> New branch ruleset, needs repository admin):
- Target branch `prod`, enforcement **Active**, bypass list empty.
- Restrict deletions; Block force pushes.
- Require a pull request before merging (blocks direct push).
- Require status checks, branch up to date not required: `Only main may go to prod`, `Backend tests`,
  `Website lint and build`, `Docs format`.
- A second ruleset for `main` with the same rules except `Only main may go to prod`.

## Deploy
1. Merge the `main -> prod` pull request with a merge commit, tag it, then on the server:
   `git fetch --tags && git checkout v<X.Y.Z>` (a tag on `prod`).
2. `docker compose up -d --build`
3. Check: `curl -s https://<api-host>/api/v1/health/` must return 200 and the version.
4. Check the site: open the Netlify address, the catalog must load shops from the API.

## Rollback (last known good version)
1. `git checkout v<previous>` on the server.
2. `docker compose up -d --build`
3. Check the health endpoint again.
Database migrations are forward-only in this project. If a release added a migration, restore
the database from a backup first (ASSUMPTION: backups are set up on the server; to confirm).

## Telegram bot on the server (webhook)

Not run on a real server yet.

1. In `src/backend/.env`: `BOT_MODE=webhook`, `TELEGRAM_WEBHOOK_URL=https://<domain>`, `TELEGRAM_WEBHOOK_SECRET=<32+ random characters>`, `TELEGRAM_CHANNEL_ID`.
2. The proxy forwards one path to the bot. Caddy in the same Docker network: `handle /telegram/webhook { reverse_proxy bot:8080 }` before the rule for the API. A proxy on the host instead needs `ports: ["127.0.0.1:8080:8080"]` on the `bot` service.
3. `docker compose up -d --build`, then send `/start` to the bot.
4. Back to polling (rollback): set `BOT_MODE=polling` and restart `bot`; it removes the webhook itself.

## Telegram accounts for staff

Each tenant or mall admin links their own: log in, open `/tenant/telegram/` or `/admin/telegram/`, press the link button, press Start in the bot, type the 6-digit code into the page. Only the superuser can edit the `telegram id` field.

## Admin two-factor login
On unless `DJANGO_ADMIN_2FA=0`. Right after deploy the superuser signs in to `/admin/` and scans the QR code; each new staff account does the same at once. Lost phone: `docker compose exec web python manage.py reset_2fa <username>`. The server clock must be correct (NTP).

## Uploaded files
Floor maps, photos, banners and videos are stored in the `media` Docker volume (`/app/src/backend/media` in `web`).
- Back it up together with the database. `docker compose down -v` deletes it.
- Django serves `media/` only with `DJANGO_DEBUG=1`. In production the reverse proxy must serve it from the volume (not set up yet).
- The proxy must accept request bodies of at least 60 MB (videos are up to 50 MB).
- The proxy must add a CORS header to `media/`: the website on Netlify reads the floor map SVG with
  `fetch`, and without the header the browser blocks it and the map does not open. Caddy example
  (not run on a server yet; mount the volume into Caddy as `mall_media:/srv/media:ro`):
  ```
  handle_path /media/* {
      header Access-Control-Allow-Origin "https://<site>.netlify.app"
      header X-Content-Type-Options nosniff
      root * /srv/media
      file_server
  }
  ```
  Check: `curl -sI https://<api-host>/media/<file>` shows `access-control-allow-origin`, and `/map` opens on the site.
