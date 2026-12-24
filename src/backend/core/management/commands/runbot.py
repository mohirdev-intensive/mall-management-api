import asyncio
import logging
import os
import re

from django.core.management.base import BaseCommand, CommandError

from core.bot import run_polling, run_webhook


def webhook_settings(env):
    """(public_url, secret, port) for webhook mode. Refuses to start without a safe setup."""
    url = env.get('TELEGRAM_WEBHOOK_URL', '')
    secret = env.get('TELEGRAM_WEBHOOK_SECRET', '')
    if not url.startswith('https://'):
        raise CommandError('TELEGRAM_WEBHOOK_URL must be the public https address of the server.')
    if not re.fullmatch(r'[A-Za-z0-9_-]{32,256}', secret):
        raise CommandError('TELEGRAM_WEBHOOK_SECRET must be 32 to 256 letters, digits, "_" or "-".')
    return url, secret, int(env.get('TELEGRAM_WEBHOOK_PORT') or 8080)


class Command(BaseCommand):
    help = 'Run the Telegram bot. BOT_MODE=polling (default) or webhook. Needs TELEGRAM_BOT_TOKEN.'

    def handle(self, *args, **options):
        token = os.environ.get('TELEGRAM_BOT_TOKEN', '')
        if not token:
            raise CommandError('TELEGRAM_BOT_TOKEN is not set. Put it in src/backend/.env (never commit it).')
        mode = os.environ.get('BOT_MODE') or 'polling'
        if mode not in ('polling', 'webhook'):
            raise CommandError('BOT_MODE must be "polling" or "webhook".')
        logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(name)s: %(message)s')
        if mode == 'webhook':
            asyncio.run(run_webhook(token, *webhook_settings(os.environ)))
        else:
            asyncio.run(run_polling(token))
