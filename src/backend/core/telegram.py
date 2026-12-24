"""Telegram account linking. Pure rules here; the bot (core/bot.py) only calls them.

Why the phone is checked against the account: a person must prove they own the phone
on their account. Telegram gives a verified contact (phone + Telegram user id), so the
bot accepts it only when the contact is the sender's own number and matches the account.
"""

import secrets
from datetime import timedelta

from django.utils import timezone

from .codes import create_code, use_code
from .models import TelegramLinkCode, User, VerificationCode
from .phone import normalize_phone

LINK_CODE_MINUTES = 15


def create_link_code(user):
    return TelegramLinkCode.objects.create(
        user=user,
        code=secrets.token_urlsafe(12),
        expires_at=timezone.now() + timedelta(minutes=LINK_CODE_MINUTES),
    )


def _valid_code(code):
    if not code:
        return None
    return (
        TelegramLinkCode.objects.select_related('user')
        .filter(code=code, used_at__isnull=True, expires_at__gt=timezone.now())
        .first()
    )


def receive_start_code(code, telegram_id):
    """The user sent /start <code>. Remember which Telegram account is linking. True if the code was valid."""
    link = _valid_code(code)
    if link is None:
        return False
    link.telegram_id = telegram_id
    link.save(update_fields=['telegram_id'])
    return True


def confirm_contact(telegram_id, contact_user_id, contact_phone):
    """The user shared their contact. Returns (ok, message_key, code).

    Nothing is verified yet: the person must type the code on the website. That proves the
    person in the browser and the owner of this Telegram account are the same one.
    """
    if contact_user_id != telegram_id:
        return False, 'contact_not_yours', None  # someone else's contact was forwarded
    link = (
        TelegramLinkCode.objects.select_related('user')
        .filter(telegram_id=telegram_id, used_at__isnull=True, expires_at__gt=timezone.now())
        .order_by('-expires_at')
        .first()
    )
    if link is None:
        return False, 'no_pending_link', None
    user = link.user
    if normalize_phone(contact_phone) != user.phone:
        return False, 'phone_mismatch', None
    if User.objects.filter(telegram_id=telegram_id).exclude(pk=user.pk).exists():
        return False, 'telegram_already_used', None

    link.used_at = timezone.now()
    link.save(update_fields=['used_at'])
    return True, 'code_sent', create_code(user, VerificationCode.Purpose.VERIFY_PHONE, telegram_id=telegram_id)


def verify_phone(user, code):
    """The code typed on the website. Links the Telegram account. True on success."""
    row = use_code(user, VerificationCode.Purpose.VERIFY_PHONE, code)
    if row is None or User.objects.filter(telegram_id=row.telegram_id).exclude(pk=user.pk).exists():
        return False
    user.phone_verified = True
    user.telegram_id = row.telegram_id
    user.save(update_fields=['phone_verified', 'telegram_id'])
    return True


STAFF_ROLES = (User.Role.TENANT, User.Role.ADMIN)


def staff_link_code(start_code, telegram_id):
    """/start <code> from a tenant's or admin's own link. None = not a staff link.

    Returns (message_key, code): the 6-digit code is typed into the admin page that made the link,
    so no phone contact is needed.
    """
    link = _valid_code(start_code)
    if link is None or link.user.role not in STAFF_ROLES:
        return None
    if User.objects.filter(telegram_id=telegram_id).exclude(pk=link.user.pk).exists():
        return 'telegram_already_used', None
    link.used_at = timezone.now()
    link.save(update_fields=['used_at'])
    return 'code_sent', create_code(link.user, VerificationCode.Purpose.LINK_STAFF, telegram_id=telegram_id)


def link_staff(user, code):
    """The code typed into the admin page. The phone is not marked as verified. True on success."""
    row = use_code(user, VerificationCode.Purpose.LINK_STAFF, code)
    if row is None or User.objects.filter(telegram_id=row.telegram_id).exclude(pk=user.pk).exists():
        return False
    user.telegram_id = row.telegram_id
    user.save(update_fields=['telegram_id'])
    return True


def unlink(user):
    user.telegram_id = None
    user.save(update_fields=['telegram_id'])
