"""Send a confirmation code: to Telegram when linked, otherwise to the verified email."""

import logging

from django.conf import settings
from django.core.mail import send_mail

from . import codes
from .bot_lang import language_for
from .bot_texts import t
from .serializers import DEFAULT_LANGUAGE

logger = logging.getLogger(__name__)

class DeliveryError(Exception):
    """The code could not be queued or sent."""


def send_code(user, purpose):
    """Create and send a code. Returns 'telegram' or 'email'."""
    from .tasks import send_code_message

    by_telegram = user.phone_verified and user.telegram_id is not None
    if not by_telegram and not user.email_verified:
        raise DeliveryError('No verified Telegram account or email.')
    # The bot language when sent to Telegram; email stays in the default language.
    lang = language_for(user.telegram_id) if by_telegram else DEFAULT_LANGUAGE
    what = t(f'code_{purpose}', lang)
    text = t('code_message', lang, what=what, code=codes.create_code(user, purpose))
    try:
        if by_telegram:
            send_code_message.apply_async(args=[user.telegram_id, text], expires=300, retry=False)
            return 'telegram'
        send_mail(subject=what, message=text, from_email=settings.DEFAULT_FROM_EMAIL,
                  recipient_list=[user.email])
        return 'email'
    except Exception as error:  # noqa: BLE001 - broker or mail server problem
        logger.warning('Could not send a %s code.', purpose, exc_info=True)
        user.verification_codes.filter(purpose=purpose, used_at__isnull=True).delete()  # allow asking again
        raise DeliveryError('The code could not be sent.') from error
