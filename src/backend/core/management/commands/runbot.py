import asyncio
import logging
import os

from django.core.management.base import BaseCommand, CommandError

from core.bot import run_bot


class Command(BaseCommand):
    help = 'Run the Telegram bot (long polling). Needs TELEGRAM_BOT_TOKEN in the environment.'

    def handle(self, *args, **options):
        token = os.environ.get('TELEGRAM_BOT_TOKEN', '')
        if not token:
            raise CommandError('TELEGRAM_BOT_TOKEN is not set. Put it in src/backend/.env (never commit it).')
        logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(name)s: %(message)s')
        asyncio.run(run_bot(token))
