"""Bot actions of mall admins (channel approval, answers) and the shopper's message to them.

Every function finds the person by the Telegram id of the sender and checks the role again:
a button or a reply text proves nothing by itself.
"""

import secrets
from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.utils import timezone

from .bot_lang import language_for
from .bot_screen import Button, Screen
from .bot_shopping import buyer_for
from .bot_texts import t
from .models import Mall, Promotion, SupportMessage
from .notifications import (
    approval_buttons,
    mall_admins,
    promotion_fingerprint,
    promotion_text,
    queue,
    tell_tenants,
)

CONTACT_LIMIT, CONTACT_WINDOW = 5, timedelta(minutes=10)
MAX_MESSAGE = 1000
PENDING_SHOWN = 10


def admin_for(telegram_id):
    return mall_admins().filter(telegram_id=telegram_id).first()


def pending_promotions(telegram_id, lang):
    """One screen per waiting promotion (also covers admins who linked after the request was sent)."""
    if admin_for(telegram_id) is None:
        return [Screen(t('not_found', lang))]
    waiting = Promotion.objects.filter(
        channel_status=Promotion.ChannelStatus.PENDING, status=Promotion.Status.PUBLISHED, ends_at__gt=timezone.now(),
    ).select_related('shop').order_by('created_at')[:PENDING_SHOWN]
    screens = [
        Screen(f"{t('approval_request', lang)}\n{promotion_text(p, lang)}",
               [[Button(b['text'], b['callback_data']) for b in row] for row in approval_buttons(p, lang)])
        for p in waiting
    ]
    return screens or [Screen(t('no_pending', lang))]


def decide(telegram_id, promotion_id, fingerprint, approve, lang):
    """(screen, notice). screen None = leave the message and only show the notice."""
    if admin_for(telegram_id) is None:
        return None, t('not_found', lang)
    with transaction.atomic():
        promotion = (
            Promotion.objects.select_for_update(of=('self',)).select_related('shop').filter(pk=promotion_id).first()
        )
        if promotion is None:
            return None, t('not_found', lang)
        if promotion.channel_status != Promotion.ChannelStatus.PENDING:
            return None, t('already_decided', lang)
        if fingerprint != promotion_fingerprint(promotion):
            return None, t('promo_changed', lang)
        if approve:
            if promotion.status != Promotion.Status.PUBLISHED or promotion.ends_at <= timezone.now():
                return None, t('promo_ended', lang)
            if not settings.TELEGRAM_CHANNEL_ID:
                return None, t('no_channel', lang)
        status = Promotion.ChannelStatus.APPROVED if approve else Promotion.ChannelStatus.REJECTED
        Promotion.objects.filter(pk=promotion.pk).update(channel_status=status)
        if approve:
            # The channel is public, so the post carries the two required languages.
            body = f"{promotion_text(promotion, 'uz-lat')}\n\n{promotion_text(promotion, 'ru')}"
            queue('📢', body, chat_id=settings.TELEGRAM_CHANNEL_ID, promotion=promotion)
        else:
            tell_tenants(promotion, 'promo_rejected')
    text = f"{promotion_text(promotion, lang)}\n\n{t('approved' if approve else 'rejected', lang)}"
    return Screen(text), None


def message_to_admins(telegram_id, text, lang):
    """A linked shopper writes to the mall. Returns the answer for the shopper."""
    user = buyer_for(telegram_id)
    if user is None:
        return t('need_link', lang)
    admins = list(mall_admins())
    if not admins:
        mall = Mall.objects.first()
        return t('contact_nobody', lang, phone=(mall.phone if mall else '') or '—')
    since = timezone.now() - CONTACT_WINDOW
    if SupportMessage.objects.filter(user=user, answered_by=None, created_at__gt=since).count() >= CONTACT_LIMIT:
        return t('contact_limit', lang)
    with transaction.atomic():
        message = SupportMessage.objects.create(user=user, ref=secrets.token_hex(5), text=text[:MAX_MESSAGE])
        for admin in admins:
            queue(f'✉️ #{message.ref}', message.text, user=admin)
    return t('contact_sent', lang)


def answer_shopper(telegram_id, ref, text, lang):
    """An admin replied to a forwarded message."""
    admin = admin_for(telegram_id)
    question = SupportMessage.objects.filter(ref=ref, answered_by=None).select_related('user').first()
    if admin is None or question is None:
        return t('not_found', lang)
    with transaction.atomic():
        SupportMessage.objects.create(user=question.user, ref=ref, text=text[:MAX_MESSAGE], answered_by=admin)
        shopper_lang = language_for(question.user.telegram_id)
        queue(t('admin_answer', shopper_lang), text[:MAX_MESSAGE], user=question.user)
    return t('answer_sent', lang)
