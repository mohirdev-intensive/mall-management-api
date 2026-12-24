"""Which language each Telegram user reads. Stored by Telegram id, so it works before linking."""

from .bot_texts import LANGUAGES
from .models import BotProfile
from .serializers import DEFAULT_LANGUAGE


def guess_language(telegram_language_code):
    """The first guess, from the language of the person's Telegram app."""
    code = (telegram_language_code or '').split('-')[0].lower()
    return {'ru': 'ru', 'en': 'en'}.get(code, DEFAULT_LANGUAGE)


def language_for(telegram_id, telegram_language_code=None):
    saved = BotProfile.objects.filter(telegram_id=telegram_id).values_list('language', flat=True).first()
    return saved or guess_language(telegram_language_code)


def set_language(telegram_id, language):
    """Save the choice. False if the language is not one of ours."""
    if language not in LANGUAGES:
        return False
    BotProfile.objects.update_or_create(telegram_id=telegram_id, defaults={'language': language})
    return True
