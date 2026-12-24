# Backend image: Django API + admin, served by gunicorn.
# Build context is the repository root (see docker-compose.yml), because settings.py
# reads the VERSION file from the repo root.
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# Run as a normal user, not root.
RUN useradd --create-home --uid 1000 app

WORKDIR /app

# Install dependencies first: this layer is reused while requirements.txt does not change.
COPY src/backend/requirements.txt /app/src/backend/requirements.txt
RUN pip install -r /app/src/backend/requirements.txt

COPY VERSION /app/VERSION
COPY --chown=app:app src/backend /app/src/backend

# COPY --chown sets the owner of the copied files only, not of the folder they are copied into.
# collectstatic writes into staticfiles/, so the app user must own that folder too.
# media/ gets a named volume (docker-compose.yml): a new volume copies this folder and its owner.
RUN mkdir -p /app/src/backend/staticfiles /app/src/backend/media \
    && chown app:app /app/src/backend /app/src/backend/staticfiles /app/src/backend/media

WORKDIR /app/src/backend
USER app

EXPOSE 8000

# Secrets are NOT in the image: they come from the environment at run time (.env file via compose).
# The entrypoint runs migrate and collectstatic, then exec's the CMD (gunicorn).
ENTRYPOINT ["sh", "./docker-entrypoint.sh"]
CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "2", "--access-logfile", "-"]
