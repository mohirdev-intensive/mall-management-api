# Lessons

One line per mistake that was corrected or gotcha that was found, plus the rule
that prevents it next time. Newest first.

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
