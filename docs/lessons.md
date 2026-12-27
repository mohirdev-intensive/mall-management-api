# Lessons

One line per mistake that was corrected or gotcha that was found, plus the rule
that prevents it next time. Newest first.

- 2026-12-27: a host name with `_` (mall_project.linux1.uz) is rejected by Django with 400 whatever ALLOWED_HOSTS says. Rule: use only letters, digits and `-` in domain names.
- 2026-12-25 — A doc script replaced every `| ochiq | |` and closed another session's open question; both sessions had used #28 → Rule: parallel sessions edit a shared table by exact row (not by a status pattern), re-read it first and check `git diff` after.
- 2026-12-25 — A local variable `orders` hid the function `orders()` and a chain of commands committed although a test failed → Rule: join test and commit with `&&` and `set -o pipefail`, never `;`.
- 2026-12-22 — The editor swap file `..env.swp` was baked into the Docker image, because `**/.env.*` does not match that name → Rule: ignore `*.swp` and `*.swo` in .dockerignore and .gitignore, and after a build look inside the image for .env and swap files.
- 2026-12-22 — The old Docker volume held only the default `auth_user` tables from before the custom User model → Rule: a volume created before AUTH_USER_MODEL must have its schema reset (check it is empty first).
- 2026-12-22 — `makemigrations` waited for input after a field was renamed to a non-empty one (Django asks for a default for existing rows) and blocked the terminal → Rule: for a rename plus new fields, write the migration by hand (RenameField + AddField with a default), then check with `makemigrations --check`.
- 2026-12-22 — simplejwt raised InvalidToken (not TokenError) for a bad refresh token, so `except TokenError` did not catch it → Rule: catch both `InvalidToken` and `TokenError` from rest_framework_simplejwt.exceptions, and test a bad token in the view.
- 2026-12-22 — After the switch from sessions to JWT, API test helpers still used force_login → Rule: when changing the auth method, change every test helper (force_login for the API becomes force_authenticate) and run the whole suite before moving on.
- 2026-12-22 — Tests passed, but the dev server gave ProgrammingError on login: `core_user.phone_verified does not exist`. The test run creates its own database, so the dev database was missing migrations 0004–0007 → Rule: after pulling or switching branches, run `manage.py migrate` on the dev database before using it.
- 2026-12-22 — Cart POST from the React site (another origin) got "Origin checking failed", and login cookies were not sent cross-origin → Rule: a React dev server must be in both DJANGO_CORS_ALLOWED_ORIGINS and DJANGO_CSRF_TRUSTED_ORIGINS, and CORS_ALLOW_CREDENTIALS must be on. Test each changing call with an Origin header.
- 2026-12-22 — `loaddata` failed with NOT NULL on `created_at`, because `auto_now_add` is skipped when a fixture is loaded → Rule: put every auto_now_add value in the fixture file, and load the fixture into the dev database before calling it done.
- 2026-12-22 — A test expected 404 for another tenant's shop, but Django admin redirects to the site index when the row is not in the user's queryset (no data leak) → Rule: test for the absence of the other tenant's data, not for one exact status code.
- 2026-12-22 — A user with role=admin got 403 on the admin list, because Django checks model permissions and our role did not grant any → Rule: when a role must have full access, give it permissions in code (User.has_perm) and test it with a request to the admin URL, not only with the model.
- 2026-12-22 — `makemigrations --check` failed with InconsistentMigrationHistory after AUTH_USER_MODEL was added, because the dev database already had the default auth migrations → Rule: set AUTH_USER_MODEL before the first migrate; if it is too late and the database is empty, reset the schema.
- 2026-12-21 — Moved `backend/` to `src/backend/` and the copied `.venv` still pointed to the old path → Rule: never move a virtualenv; delete it and recreate it in the new folder.
- 2026-12-21 — Docker container (non-root user) could not run `collectstatic`: `COPY --chown` changes the owner of the copied files, not of the folder that holds them → Rule: in the Dockerfile, create and chown the folders the app writes to, then check `docker compose logs web` after every Dockerfile change.
- 2026-12-21 — Port 5432 was already used by a local PostgreSQL, so the Docker database could not use it → Rule: change the host port in docker-compose.yml (5433), keep the container port 5432.
- 2026-12-21 — `startproject` wrote a real-looking SECRET_KEY into settings.py → Rule: secrets come only from backend/.env (or the server environment); check settings.py before every commit.

<!--
- YYYY-MM-DD — <what happened> → Rule: <what we do from now on>
  e.g. 2026-12-20 — Deploy failed because .env was missing on the server → Rule: every new env var goes into .env.example in the same commit.
-->

- 2026-12-23 — Order status messages are written in `Order.save()`; `QuerySet.update()` skips `save()` → Rule: change an order status only through `save()`, never `update()`.
- 2026-12-24 — Bot crashed twice at start: about 2-3 of 10 connections to api.telegram.org time out on this network (host and container alike) → Rule: test the same request on the host before blaming Docker; long-running services get `restart: unless-stopped`.
- 2026-12-24 — 4 of 10 seeded shops were invisible: they were put on an existing unpublished floor → Rule: after loading data, check it through the public API, not only by counting rows.
- 2026-12-26: Telegram may send a contact's phone without `+`; phone verification rejected it. Rule: normalise external formats in one place and test with the form the real service sends.
