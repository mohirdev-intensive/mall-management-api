# Changelog

Notable changes to this project. Newest first. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), versions: [SemVer](https://semver.org/).

## 2026-12-26 — Fixes from the independent review (0.21.1)
Source: /code-review of feat/frontend, 2026-12-26

### Changed
- A Telegram password reset keeps a verified e-mail of an account with an unproven phone, but it must be confirmed again.
- Old e-mail confirmation links stop working after a password change.

### Fixed
- An empty `DJANGO_ADMIN_2FA=` no longer turns two-factor login off.
- An ended session signs the website out; public pages and logout keep working.
- A password reset by e-mail ends the other sessions.
- The 2FA code page has a button to sign in with another account.
- The bot's "try again in a minute" now works for a password reset.
- Netlify no longer skips a build without cache or a redeploy of the same commit.
- docs/DEPLOY.md asks for the CORS header the floor map needs on `media/`.

## 2026-12-26 — Featured shops and the shop's floor on the website (0.21.0)
Source: Ilyos, 2026-12-26

### Added
- Home page shows the mall's chosen shops; with none chosen, the first shops under "Shops".
- The order page shows the shop's floor and a link to it on the map.
- Instagram posts and videos play in a window on the site; nothing is loaded from Instagram before a tap.
- Videos and photos in a row show 4 at a time (fewer on phones) and move one by one with arrows or a swipe.

## 2026-12-26 — Password reset through the bot on the website (0.20.0)
Source: Ilyos, 2026-12-26

### Added
- Login and reset pages link to the bot; `/reset?step=code` takes phone, code and new password.
- `/verify?step=code` opens the code field at once; the bot's button leads there.
- `VITE_TELEGRAM_BOT_USERNAME` for the website (public value; empty hides the bot button).

### Changed
- The website no longer asks for a reset code itself: the bot gives it.

### Fixed
- The same error sentence is not shown twice.

## 2026-12-26 — Button to the website after the bot's code (0.19.0)
Source: Ilyos, 2026-12-26

### Added
- After the bot sends a code for phone verification or password reset, a button opens the page where it is typed. Shown only when `DJANGO_FRONTEND_URL` is a public https address.

### Fixed
- Phone verification in the bot failed when Telegram sent the contact's number without `+`.

## 2026-12-26 — Password reset through the Telegram bot (0.18.0)
Source: Ilyos, 2026-12-26

### Added
- `https://t.me/<bot>?start=reset`: the customer shares their own contact and gets a reset code, even if Telegram was never linked.

### Changed
- A reset with a Telegram code ends the other sessions.
- A bot reset of an account whose phone was never verified verifies it, links Telegram and removes the e-mail typed at registration.

## 2026-12-26 — Item pictures, featured shops and shop address in orders (0.17.0)
Source: Ilyos, 2026-12-26 (BACKEND_BRIEF part B and the other open backend items)

### Added
- Products and services have a picture (5 MB); `image` in the shop, item, cart and order answers.
- `GET /api/v1/shops/?page_size=` (20 by default, at most 100) and `?featured=true`; `is_featured` in the answer. Only `/admin/` sets it.
- Order answers give the shop's `slug`, `floor` and `zone_id` (null while the site does not show the shop) and the line's `item_id`.
- Saving a floor with a new map warns about zone ids that are not in it.
- The bot tells a shop's tenants about a new comment, with a button to complain.
- SMTP settings are read from `.env` (`DJANGO_EMAIL_*`).

## 2026-12-26 — Empty shop places on the floor map (0.16.0)
Source: Ilyos, 2026-12-26

### Added
- The mall admin marks empty places on a floor in `/admin/`: for rent, opening soon or repair, with area and phone.
- `GET /api/v1/floors/` returns `spaces` for every floor: `zone_id`, `status`, `area_m2`, `phone` (the mall's phone when empty). A zone held by a published shop is left out.
- Website map: marked places look different, have a legend and show status, area and a phone to call. A shop place with no shop and no mark answers "no information yet" with the mall's phone.

### Changed
- Shop page: up to 3 Instagram covers sit beside the shop's details, the full list moves lower only when there are more; the photo is shorter.

## 2026-12-26 — New website in design D (0.15.0)
Source: Ilyos, 2026-12-26 ("frontend_brief.md ... shu yo'riqnoma asosida frontend qismini tayyorla")

### Added
- Website in `src/frontend/` (React, TypeScript, Vite): home, shops with search and filters, shop, product, floor map with clickable zones, promotions.
- Register, verify, log in, reset password, profile, cart, checkout with a code, orders.
- Ratings and comments, Instagram and video blocks.
- 4 languages (Uzbek Latin and Cyrillic, Russian, English); layout for phones from 360 px.

## 2026-12-25 — Two-factor admin login and Instagram covers (0.14.0)
Source: Ilyos, 2026-12-25

### Added
- `/admin/` and `/tenant/` ask for a code from an authenticator app after the password (django-otp). On by default; `DJANGO_ADMIN_2FA=0` turns it off. `manage.py reset_2fa <username>` for a lost phone.
- Instagram posts have a cover image and a title in 4 languages; the API also returns the shop.
- `GET /api/v1/instagram/?scope=all` (mall and shop posts, at most 12) and `?kind=video`.
- `docs/ADMIN_GUIDE.md`: what each admin role does and how.

### Changed
- Instagram links must be https Instagram addresses.
- `scripts/upload_floor_maps.py` asks for the 2FA code.

## 2026-12-25 — Demo floor maps and hidden Instagram posts (0.13.0)
Source: Ilyos, 2026-12-25

### Added
- Five demo floor maps and an isometric view in `docs/maps/`, drawn by `scripts/make_floor_maps.py`. Test data only; the server gets its own.
- `scripts/upload_floor_maps.py`: uploads the maps through `/admin/` of a local server and fills the shops' Zone ID.

### Changed
- `docs/FRONTEND_BRIEF.md` rewritten as the starting document for the frontend.

### Fixed
- Unpublished Instagram posts no longer show on the shop page.

## 2026-12-25 — Tenants and admins link their own Telegram (0.12.0)
Source: Ilyos, 2026-12-25

### Added
- Pages `/tenant/telegram/` and `/admin/telegram/`: link and unlink your own Telegram with a one-time link and a 6-digit code.

### Changed
- The `telegram id` field is no longer shown to the mall admin; only the superuser can edit it.

## 2026-12-25 — Mall admin and tenants have separate duties (0.11.0)
Source: Ilyos, 2026-12-25 ("the mall admin must not interfere with the tenant's work")

### Added
- Mall photos and mall news: managed in `/admin/`, returned by `mall/` and `GET /api/v1/news/`.
- Tenants can complain about a commentary; the superuser sees complaints and decides.

### Changed
- The mall admin role can no longer see or change items, promotions, orders or a shop's content. It opens shops (as drafts), places them, assigns tenants and creates tenant accounts. Only the superuser can do everything.
- Tenants publish their own shop; publishing needs the description in 4 languages.
- `/tenant/` is for tenants only.
- The channel question for a promotion, `/promos` and the daily report go to the shop's tenant, about their own shops only.
- Failed-message alerts to mall admins show only the count.

### Removed
- Pinned promotions (`is_pinned`, `?pinned=true`).

## 2026-12-25 — Videos, product page and commentaries (0.10.0)
Source: Ilyos, 2026-12-25

### Added
- Videos for the mall, shops and items: MP4 up to 50 MB or a YouTube / Instagram link. Uploaded in `/admin/` (all) and `/tenant/` (own shops and items).
- `GET /api/v1/items/{id}/`: one product with its shop, videos and rating.
- Commentaries about the mall, a shop or an item, with optional 1–5 stars and an "is buyer" mark. Stars for shops and items need a finished order. Admins can hide; tenants can reply.
- `videos` and `rating` in the mall and shop answers.
- Optional customer name (`name` at registration, `PATCH /api/v1/auth/me/`), shown next to commentaries.

### Fixed
- Uploaded files are kept in the `media` Docker volume. Before, a rebuild of the container deleted them.

## 2026-12-25 — Bot: order actions, mute, news, daily report, failure alerts (0.9.0)
Source: Ilyos, 2026-12-25

### Added
- Tenants accept or cancel a new order from the bot (cancel asks twice; own shops only).
- Buyers switch order status messages off or on in "My orders". Codes and admin answers are still sent.
- `/news <text>`: a mall admin previews a news item and posts it to the channel.
- Daily report to mall admins at 09:00 Tashkent time for the day before; `/report` shows today.
- Mall admins are told about messages that could not be delivered (checked every 10 minutes).

## 2026-12-25 — Telegram bot for staff, contact and webhook (0.8.0)
Source: Ilyos, 2026-12-25 (add what the bot was missing)

### Added
- Tenants with a linked Telegram get a message about each new order of their shop.
- Publishing a promotion asks the mall admins in the bot; after approval it is posted to the mall channel (`TELEGRAM_CHANNEL_ID`) and the tenant is told. `/promos` lists what is waiting. The website is not affected.
- "Contact the admin": a linked shopper's message goes to the mall admins, their reply comes back (5 messages per 10 minutes, history in `/admin/`).
- Webhook mode for the server (`BOT_MODE=webhook`) with a required secret.
- `/id` command and a `telegram id` field on users in `/admin/` to link staff.

## 2026-12-25 — Telegram bot: 4 languages, catalog, cart and orders (0.7.0)
Source: Ilyos, 2026-12-25 (finish the bot work in the agreed order)

### Added
- The bot speaks Uzbek Latin, Uzbek Cyrillic, Russian and English. The choice is saved per Telegram user (migration 0005).
- Menu buttons: catalog, search, cart, orders, language. `/search <name>` and plain text search shops by shop or item name.
- Catalog in the bot: by category or floor, shop card, items with prices.
- Cart in the bot: add, change quantity, remove. Checkout with a confirmation button, without a code. A cart changed after the confirmation screen is not ordered.
- Order list and order details in the bot.
- "Open on the website" buttons, shown only when `DJANGO_FRONTEND_URL` is a public https address.

### Changed
- Confirmation codes sent by Telegram and order status messages use the buyer's bot language.
- The bot answers in private chats only and drops more than 20 messages per 10 seconds from one person.

## 2026-12-22 — Katalog, akkauntlar, savat, bot: Stage 2–6 backend (0.6.0)
Source: Ilyos, 2026-12-22 ("27 dekabrgacha reja bo'yicha hammasini tugatamiz")

### Added
- Background job queue: Redis and a Celery worker in `docker compose` (services `redis` and `worker`). Redis has no published port and needs `REDIS_PASSWORD`. Containers restart automatically.
- 6-digit confirmation codes: the phone is verified only after the code from the bot is typed on the website; checkout on the website needs a code (Telegram or email); password reset through Telegram.
- `docs/FRONTEND_BRIEF.md`: requirements for the separate frontend session.
- OpenAPI schema for all 25 operations (`docs/openapi.yaml`), Swagger UI at `/api/v1/docs/` (public while `DEBUG=1`, staff only otherwise). Tests fail when an endpoint is not described or the file is out of date.
- Demo data command `manage.py seed_demo`: 10 shops (goods and services) with 20 items each; safe to run again.
- API documentation in Uzbek (`docs/API.md`) and a Postman collection (`docs/postman_collection.json`), generated by `scripts/api_docs.py`, which calls all 25 endpoints on a local server.
- The Telegram bot runs as the `bot` service in `docker compose`. It reconnects to the database after a database restart, and a leading `@` in `TELEGRAM_BOT_USERNAME` no longer breaks the link URL.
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
