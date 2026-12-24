"""Celery app: background jobs (bot messages) run in the "worker" container.

Django adds a job to the Redis queue, the worker takes it from there
(decisions 2026-12-22). Tasks live in <app>/tasks.py and are found automatically.
"""

import os

from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('mall')
# Every Django setting that starts with CELERY_ configures Celery.
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()
