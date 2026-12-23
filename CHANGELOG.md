# Changelog

Notable changes to this project. Newest first. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), versions: [SemVer](https://semver.org/).

## 2026-12-22 — Katalog, akkauntlar, savat, bot: Stage 2–6 backend (0.6.0)
Source: Ilyos, 2026-12-22 ("27 dekabrgacha reja bo'yicha hammasini tugatamiz")

### Added
- Background job queue: Redis and a Celery worker in `docker compose` (services `redis` and `worker`). Redis has no published port and needs `REDIS_PASSWORD`. Containers restart automatically.
- Telegram message to the buyer when their order status changes (buyers who linked Telegram; Uzbek Latin only). Failed sends are retried after 1, 5 and 15 minutes; a task every minute queues anything left behind; failed messages and their reason are visible in `/admin/`.
- Data models: Mall, Floor (4-language description, SVG map, photos), Category, Shop (ManyToMany tenants, photos, Instagram links), Item (sellable quantity), Promotion (discount, pinned, approval status, channel date), InstagramPost, Notification.
- Customer accounts: register and log in with phone + password, log out, profile, email verification link, password reset by verified email, Telegram account linking.
- Phone-based login backend; verification flags on the user (phone, email, Telegram).
- Cart in the database and checkout: one order per shop, all or nothing, price copied at checkout. Only verified customers may buy.
- Tenant console (/tenant/) for orders: tenants see and change the status of their own shops' orders.
- Public catalog API: mall, categories, floors, shops (search in 4 languages, "this language only" filter, category and floor filters, pagination), shop detail, active promotions, mall Instagram posts.
- Floor SVG maps are checked on upload (scripts, event handlers and external links are rejected).
- Telegram bot (aiogram): `python manage.py runbot` links an account after a phone check. Needs TELEGRAM_BOT_TOKEN.
- React site (frontend): home, catalog with URL filters, shop page, interactive floor map (zoom and pan), 4 interface languages, mobile layout for 360 px.
- Demo data fixture `core/fixtures/demo_catalog.json` and a demo floor map `core/fixtures/demo_floor_0.svg`.
- Rate limits: 10 requests per minute for login, register and reset; 300 per minute for other public calls.
- Production HTTPS settings (secure cookies, proxy header, redirect, HSTS), switched on by environment variables.
- React pages: login, register, account (email link, Telegram link button, logout), cart (change quantity, remove, checkout), orders list.
- "Add to cart" button on the shop page for products (buyers only; guests see a login link).
- Login guard: account, cart and orders pages ask guests to log in.

### Changed
- Shop owner is now a list of tenants (ManyToMany), not one owner.
- The tenant cabinet stays on the Django admin (decision 2026-12-22); no separate React cabinet.
- All model IDs are UUID4 (not counters). The initial migrations were regenerated: the dev database was recreated, no real data existed.
- The API uses JWT: the access token is sent in the Authorization header and kept in browser memory; the refresh token is an httpOnly cookie that is rotated and blacklisted at logout. The CSRF endpoint is removed. The Django admin sites keep sessions.
- Order lines keep the item name in all 4 languages; the order shows the name in the buyer's language.

### Fixed
- Editor swap files (which can hold a copy of `.env`) are no longer copied into the Docker image or committed.
- Cross-origin login and cart calls: the API now allows cookies from the React site (`CORS_ALLOW_CREDENTIALS`). Without it the browser dropped the session.
- `.env.example` explains that `DJANGO_CSRF_TRUSTED_ORIGINS` is also needed for local React development (POST requests).

## 2026-12-21 — Poydevor: Django API, React frontend, PostgreSQL ulanishi (0.1.0)
Source: Ilyos, 2026-12-21 ("Stage 1 ni boshlaymiz")

### Added
- Django 5.2 LTS backend with Django REST Framework; PostgreSQL database.
- Health endpoint `GET /api/v1/health/`: returns status, version and database state (200, or 503 if the database fails).
- Settings read secrets and environment values from `src/backend/.env`; the app does not start without `DJANGO_SECRET_KEY`.
- React + TypeScript frontend (Vite, `src/frontend/`) that shows the API health status. The API address comes from `VITE_API_BASE_URL`.
- Docker setup for the backend: `src/backend/Dockerfile` (gunicorn, non-root user), `src/backend/docker-entrypoint.sh` (migrate and collectstatic on start) and `docker-compose.yml` (PostgreSQL 18 + API).
- CORS for the Netlify frontend (`DJANGO_CORS_ALLOWED_ORIGINS`), WhiteNoise for the admin static files.
- `netlify.toml` for the frontend build on Netlify.
- Site languages set to uz, ru, en.
- Tests for the health endpoint (success, database failure, method not allowed) and for CORS (listed origin allowed, other origin not).

### Changed
- Code moved to `src/backend/` and `src/frontend/` (the repository root keeps Docker, docs and VERSION).
- The development proxy in Vite was removed: the frontend calls the API directly, the same way as in production.

<!--
Every release (end of a stage) gets one entry. The version in parentheses equals the VERSION file.

## YYYY-MM-DD — Short description (X.Y.Z)
Source: <who asked>, <date> (<their words or the reason>)

### Added
- One item per bullet; the first line stands alone.
### Changed
### Fixed
### Removed

Then: git tag -a vX.Y.Z -m "Short description" && git push --tags
-->
