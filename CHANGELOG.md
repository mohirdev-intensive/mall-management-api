# Changelog

Notable changes to this project. Newest first. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), versions: [SemVer](https://semver.org/).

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
