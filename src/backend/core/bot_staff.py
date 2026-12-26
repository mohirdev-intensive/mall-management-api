"""Bot actions of tenants (their orders, their promotions, their report) and of mall admins (news,
answers), and the shopper's message to the mall.

Every function finds the person by the Telegram id of the sender and checks the role again:
a button or a reply text proves nothing by itself.
"""

import secrets
from datetime import timedelta

from django.conf import settings
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from .bot_lang import language_for
from .bot_screen import Button, Screen
from .bot_shopping import buyer_for
from .bot_texts import t
from .models import Commentary, Mall, Notification, Order, Promotion, Shop, SupportMessage, User
from .notifications import (
    approval_buttons,
    mall_admins,
    order_buttons,
    order_summary,
    promotion_fingerprint,
    promotion_text,
    queue,
)
from .reports import report_text, report_title

CONTACT_LIMIT, CONTACT_WINDOW = 5, timedelta(minutes=10)
MAX_MESSAGE = 1000
PENDING_SHOWN = 10
MAX_NEWS = 3000
MAX_COMPLAINT = 300


def admin_for(telegram_id):
    return mall_admins().filter(telegram_id=telegram_id).first()


def shops_of(telegram_id):
    """The shops this person runs as a tenant."""
    return Shop.objects.filter(
        tenants__telegram_id=telegram_id, tenants__role=User.Role.TENANT, tenants__is_active=True)


def pending_promotions(telegram_id, lang):
    """One screen per waiting promotion of the tenant's shops (also for tenants who linked later)."""
    if not shops_of(telegram_id).exists():
        return [Screen(t('not_found', lang))]
    waiting = Promotion.objects.filter(
        channel_status=Promotion.ChannelStatus.PENDING, status=Promotion.Status.PUBLISHED, ends_at__gt=timezone.now(),
        shop__in=shops_of(telegram_id),
    ).select_related('shop').order_by('created_at')[:PENDING_SHOWN]
    screens = [
        Screen(f"{t('approval_request', lang)}\n{promotion_text(p, lang)}",
               [[Button(b['text'], b['callback_data']) for b in row] for row in approval_buttons(p, lang)])
        for p in waiting
    ]
    return screens or [Screen(t('no_pending', lang))]


def decide(telegram_id, promotion_id, fingerprint, approve, lang):
    """A tenant sends their promotion to the channel, or not.

    (screen, notice). screen None = leave the message and only show the notice.
    """
    with transaction.atomic():
        promotion = (
            Promotion.objects.select_for_update(of=('self',)).select_related('shop')
            .filter(pk=promotion_id, shop__in=shops_of(telegram_id)).first()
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
    text = f"{promotion_text(promotion, lang)}\n\n{t('approved' if approve else 'rejected', lang)}"
    return Screen(text), None


def tenant_order(telegram_id, order_id):
    """The order, only if this person is a tenant of its shop."""
    return (
        Order.objects.filter(
            pk=order_id, shop__tenants__telegram_id=telegram_id,
            shop__tenants__role=User.Role.TENANT, shop__tenants__is_active=True,
        )
        .select_related('shop')
        .first()
    )


def order_screen(order, lang, note=''):
    text = f"{t('order', lang, number=order.number)}\n{order_summary(order, lang)}\n{t('status', lang)}: {t(f'status_{order.status}', lang)}"
    rows = [[Button(b['text'], b['callback_data']) for b in row] for row in order_buttons(order, lang)]
    return Screen(f'{text}\n\n{note}' if note else text, rows)


def ask_cancel(telegram_id, order_id, lang):
    """Cancelling cannot be undone, so it takes a second press."""
    order = tenant_order(telegram_id, order_id)
    if order is None or order.status not in ('new', 'accepted'):
        return (None, t('not_found', lang)) if order is None else (order_screen(order, lang), None)
    screen = order_screen(order, lang, t('confirm_cancel', lang))
    screen.rows = [[Button(t('yes_cancel', lang), f'ocy:{order.pk.hex}'), Button(t('back', lang), f'ob:{order.pk.hex}')]]
    return screen, None


def show_order(telegram_id, order_id, lang):
    order = tenant_order(telegram_id, order_id)
    return (order_screen(order, lang), None) if order else (None, t('not_found', lang))


def set_order_status(telegram_id, order_id, new_status, lang):
    """Accept (from new) or cancel (from new or accepted). The buyer is told by Order.save()."""
    allowed = {'accepted': ('new',), 'cancelled': ('new', 'accepted')}
    if tenant_order(telegram_id, order_id) is None:
        return None, t('not_found', lang)
    with transaction.atomic():
        order = Order.objects.select_for_update(of=('self',)).select_related('shop').get(pk=order_id)
        if order.status not in allowed[new_status]:
            return order_screen(order, lang), t('order_moved', lang)
        order.status = new_status
        order.save(update_fields=['status'])
    return order_screen(order, lang), None


def today_report(telegram_id, lang):
    """Today's orders of the tenant's own shops."""
    shops = list(shops_of(telegram_id))
    if not shops:
        return Screen(t('not_found', lang))
    day = timezone.localdate()
    return Screen(f'{report_title(day, lang)}\n{report_text(day, lang, shops)}')


def tenant_commentary(telegram_id, commentary_id):
    """The commentary, only if it is about a shop (or its item) this person runs."""
    shops = shops_of(telegram_id)
    return Commentary.objects.filter(
        Q(shop__in=shops) | Q(item__shop__in=shops), pk=commentary_id, is_hidden=False).first()


def complain(telegram_id, commentary_id, text, lang):
    """A tenant's reason. The superuser reads it and decides; nothing is hidden here."""
    commentary = tenant_commentary(telegram_id, commentary_id)
    text = (text or '').strip()
    if commentary is None or not text:
        return t('not_found', lang)
    Commentary.objects.filter(pk=commentary.pk).update(complaint=text[:MAX_COMPLAINT])  # keeps updated_at
    return t('complaint_sent', lang)


def news_preview(telegram_id, text, lang):
    """The preview is exactly what will be posted; the button posts the text of this message."""
    if admin_for(telegram_id) is None:
        return Screen(t('not_found', lang))
    text = (text or '').strip()
    if not text:
        return Screen(t('news_usage', lang))
    if len(text) > MAX_NEWS:
        return Screen(t('news_too_long', lang, count=MAX_NEWS))
    return Screen(text, [[Button(t('news_send', lang), 'ny'), Button(t('news_drop', lang), 'nn')]])


def publish_news(telegram_id, text, lang):
    """(screen, notice)."""
    if admin_for(telegram_id) is None or not text:
        return None, t('not_found', lang)
    if not settings.TELEGRAM_CHANNEL_ID:
        return None, t('no_channel', lang)
    recent = timezone.now() - CONTACT_WINDOW
    if Notification.objects.filter(chat_id=settings.TELEGRAM_CHANNEL_ID, body=text, created_at__gt=recent).exists():
        return Screen(f"{text}\n\n{t('news_sent', lang)}"), None  # the button was pressed twice
    queue('📢', text, chat_id=settings.TELEGRAM_CHANNEL_ID)
    return Screen(f"{text}\n\n{t('news_sent', lang)}"), None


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
