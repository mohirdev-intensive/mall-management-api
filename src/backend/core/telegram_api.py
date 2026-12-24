"""Sends one message through the Telegram Bot API (used by the Celery worker).

The bot token is part of the URL, so the URL is never put into an error message or a log.
"""

import http.client
import json
import os
import urllib.error
import urllib.request

API = 'https://api.telegram.org'
TIMEOUT_SECONDS = 10


class TelegramError(Exception):
    def __init__(self, message, permanent=False):
        super().__init__(message)
        self.permanent = permanent  # True: trying again cannot help


def send_message(chat_id, text, buttons=None):
    token = os.environ.get('TELEGRAM_BOT_TOKEN', '')
    if not token:
        raise TelegramError('TELEGRAM_BOT_TOKEN is not set.')
    payload = {'chat_id': chat_id, 'text': text}
    if buttons:
        payload['reply_markup'] = {'inline_keyboard': buttons}
    request = urllib.request.Request(
        f'{API}/bot{token}/sendMessage',
        data=json.dumps(payload).encode(),
        headers={'Content-Type': 'application/json'},
    )
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            response.read()
    except urllib.error.HTTPError as error:
        # 400 = wrong chat, 403 = the user blocked the bot. 429 and 5xx are temporary.
        raise TelegramError(f'Telegram answered {error.code}.', permanent=error.code in (400, 403)) from None
    except (OSError, http.client.HTTPException) as error:  # no network, timeout, broken answer
        raise TelegramError(f'Telegram is unreachable ({type(error).__name__}).') from None
