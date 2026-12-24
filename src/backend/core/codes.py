"""Six-digit confirmation codes, sent by Telegram (or email) and typed on the website.

Only a keyed hash is stored. A code lives 5 minutes, allows 5 tries and works once.
"""

import secrets
from datetime import timedelta

from django.db import transaction
from django.utils import timezone
from django.utils.crypto import constant_time_compare, salted_hmac

from .models import VerificationCode

LIFETIME = timedelta(minutes=5)
MAX_ATTEMPTS = 5
RESEND_AFTER = timedelta(seconds=60)


def _hash(user, purpose, code):
    return salted_hmac(f'core.codes.{purpose}', f'{user.pk}:{code}', algorithm='sha256').hexdigest()


def recently_sent(user, purpose):
    """True while a new code would be too soon (stops message flooding)."""
    return VerificationCode.objects.filter(
        user=user, purpose=purpose, used_at__isnull=True, created_at__gt=timezone.now() - RESEND_AFTER,
    ).exists()


def create_code(user, purpose, telegram_id=None):
    """Return a new code. Older unused codes of the same purpose stop working."""
    code = f'{secrets.randbelow(10**6):06d}'
    now = timezone.now()
    VerificationCode.objects.filter(user=user, purpose=purpose, used_at__isnull=True).update(used_at=now)
    VerificationCode.objects.create(
        user=user, purpose=purpose, telegram_id=telegram_id,
        code_hash=_hash(user, purpose, code), expires_at=now + LIFETIME,
    )
    return code


@transaction.atomic
def use_code(user, purpose, code):
    """Return the row if the code is right (and mark it used), else None. Wrong tries are counted."""
    row = (
        VerificationCode.objects.select_for_update()
        .filter(user=user, purpose=purpose, used_at__isnull=True, expires_at__gt=timezone.now())
        .order_by('-created_at')
        .first()
    )
    if row is None or row.attempts >= MAX_ATTEMPTS:
        return None
    if not constant_time_compare(row.code_hash, _hash(user, purpose, str(code).strip())):
        row.attempts += 1
        row.save(update_fields=['attempts'])
        return None
    row.used_at = timezone.now()
    row.save(update_fields=['used_at'])
    return row
