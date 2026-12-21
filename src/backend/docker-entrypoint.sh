#!/bin/sh
# Runs once each time the container starts, before the main command (gunicorn).
#   1. apply database migrations
#   2. collect static files (the Django admin needs them; WhiteNoise serves them)
#   3. hand over to the main command with exec, so gunicorn becomes PID 1 and gets stop signals
# Secrets come from the environment (docker compose env_file). Nothing secret is written here.
set -eu

python manage.py migrate --noinput
python manage.py collectstatic --noinput

exec "$@"
