# Deploy and rollback

> Status: **not executed on the server yet**. The website runs on Netlify, the backend on a
> DigitalOcean server behind the server's shared Caddy.

## What runs where
- Website: Netlify, base directory `src/frontend`, build `npm run build`, publish `dist`,
  **production branch `prod`**. Variables: `VITE_API_BASE_URL=https://<api-host>` and
  `VITE_TELEGRAM_BOT_USERNAME` (public values, never a token).
- Backend: DigitalOcean server, `docker-compose.prod.yml`: `web` (gunicorn), `db`, `redis`,
  `worker` (Celery), `bot` (long polling). No port is published.
- HTTPS: the shared Caddy in `/opt/caddy`, which reaches `web` over the Docker network `proxy`.
- Local development uses `docker-compose.yml` instead. Do not run it on the server: it publishes
  the database port.

## Before the first deploy
- [ ] A DNS A record for `<api-host>` points to the server.
- [ ] The shared Caddy runs and the network exists (`docker network ls` shows `proxy`).
- [ ] Server `.env` is filled in (next section) with new secrets, not the local ones.
- [ ] The local bot is stopped: one token, one running bot.
- [ ] Independent review (`/code-review`) of the 0.21.1 auth fixes.
- [ ] Do not run `seed_demo` on a real site. Enter the mall's phone as `+998...`.

## First deploy on the server
```bash
git clone -b prod https://github.com/mohirdev-intensive/mall-management-api.git
cd mall-management-api
cp .env.example src/backend/.env && chmod 600 src/backend/.env   # then fill it in
docker compose -f docker-compose.prod.yml up -d --build
docker compose -f docker-compose.prod.yml ps                     # all services "running"
docker compose -f docker-compose.prod.yml exec web python manage.py createsuperuser
```
Then configure Caddy (below). Migrations run by themselves when `web` starts.

## Caddy
Do this after the first `up`, which creates the volume `mall_media`.

1. `/opt/caddy/conf/sites/mall.caddy` (replace both host names):
   ```
   <api-host> {
     encode zstd gzip
     request_body {
       max_size 60MB
     }
     handle_path /media/* {
       header Access-Control-Allow-Origin "https://<site>.netlify.app"
       header X-Content-Type-Options nosniff
       root * /srv/mall-media
       file_server
     }
     handle {
       reverse_proxy mall-web:8000
     }
   }
   ```
2. In `/opt/caddy/compose.yaml` add the media volume (keep what is already there):
   ```yaml
   services:
     caddy:
       volumes:
         - mall_media:/srv/mall-media:ro
   volumes:
     mall_media:
       external: true
   ```
3. Apply. `up -d` recreates Caddy, so **every site on the server is down for a few seconds**:
   ```bash
   cd /opt/caddy
   docker compose run --rm caddy caddy validate --config /etc/caddy/Caddyfile
   docker compose up -d
   ```
   Later changes of `mall.caddy` only need `docker compose exec caddy caddy reload --config /etc/caddy/Caddyfile`.

Why the CORS header: the website reads the floor map SVG with `fetch` from another domain;
without the header the map does not open. `60MB`: videos are up to 50 MB.
Django static files (admin CSS) are served by WhiteNoise inside `web`; Caddy needs nothing for them.

## Secrets (never in git)
`src/backend/.env` on the server:

```ini
DJANGO_SECRET_KEY=
DJANGO_ALLOWED_HOSTS=<api-host>
DJANGO_CORS_ALLOWED_ORIGINS=https://<site>.netlify.app
DJANGO_CSRF_TRUSTED_ORIGINS=https://<site>.netlify.app,https://<api-host>
DJANGO_FRONTEND_URL=https://<site>.netlify.app
POSTGRES_DB=
POSTGRES_USER=
POSTGRES_PASSWORD=
REDIS_PASSWORD=
TELEGRAM_BOT_TOKEN=
TELEGRAM_BOT_USERNAME=
TELEGRAM_CHANNEL_ID=
DJANGO_EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
DJANGO_EMAIL_HOST=
DJANGO_EMAIL_PORT=587
DJANGO_EMAIL_HOST_USER=
DJANGO_EMAIL_HOST_PASSWORD=
DJANGO_EMAIL_USE_SSL=0
DJANGO_DEFAULT_FROM_EMAIL=
# After HTTPS works:
DJANGO_HSTS_SECONDS=31536000
```
`DJANGO_DEBUG=0` and `DJANGO_BEHIND_PROXY=1` are set by `docker-compose.prod.yml`. Caddy already
redirects HTTP to HTTPS.

Known limit: the site (`netlify.app`) and the API are on different domains, so a browser that
blocks third-party cookies (Safari) signs the buyer out on reload. A shared parent domain
(`www.` and `api.`) removes it.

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

## Deploy (every next release)
1. Merge the `main -> prod` pull request with a merge commit and tag it (`v<X.Y.Z>`).
2. On the server, back up first:
   `docker compose -f docker-compose.prod.yml exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" "$POSTGRES_DB"' > ~/mall-$(date +%F-%H%M).sql`
3. `git fetch --tags && git checkout v<X.Y.Z> && docker compose -f docker-compose.prod.yml up -d --build`
4. Check: `curl -s https://<api-host>/api/v1/health/` returns 200 and the version.
5. Check the site: the catalog loads, `/map` shows the floor map, sign in works after a reload.

## Rollback (last known good version)
1. `git checkout v<previous> && docker compose -f docker-compose.prod.yml up -d --build`
2. Check the health endpoint again.

Database migrations are forward-only. If the release added a migration, restore the backup from
step 2 into an empty database before starting the old version (not rehearsed yet).
Netlify: Deploys -> pick the previous deploy -> "Publish deploy".

## Telegram bot on the server
It uses long polling and needs nothing else. Check: `docker compose -f docker-compose.prod.yml logs bot`
shows `Run polling for bot`.

Optional webhook (not run on a real server): set `BOT_MODE=webhook`, `TELEGRAM_WEBHOOK_URL=https://<api-host>`,
`TELEGRAM_WEBHOOK_SECRET=<32+ random characters>`; give `bot` the same `networks` block as `web` with
the alias `mall-bot`; add `handle /telegram/webhook { reverse_proxy mall-bot:8080 }` (on separate lines)
to `mall.caddy`. Back: set `BOT_MODE=polling`.

## Telegram accounts for staff

Each tenant or mall admin links their own: log in, open `/tenant/telegram/` or `/admin/telegram/`, press the link button, press Start in the bot, type the 6-digit code into the page. Only the superuser can edit the `telegram id` field.

## Admin two-factor login
On unless `DJANGO_ADMIN_2FA=0`. Right after deploy the superuser signs in to `/admin/` and scans the QR code; each new staff account does the same at once. Lost phone: `docker compose -f docker-compose.prod.yml exec web python manage.py reset_2fa <username>`. The server clock must be correct (NTP).

## Uploaded files
Floor maps, photos, banners and videos are in the volume `mall_media`. Back it up together with the
database. `docker compose down -v` deletes both: never use `-v` on the server.
