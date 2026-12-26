"""Bot messages: the Notification table is the source of truth (decisions 2026-12-23).

1. The event writes a "pending" row in its own transaction.
2. After commit, only the row id goes to the Redis queue.
3. The worker sends it. If anything fails, the row stays pending and is queued again.
"""

import hashlib
import logging
from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from .bot_lang import language_for, wants_order_updates
from .bot_texts import t
from .models import Notification, Promotion, User
from .serializers import localized
from .telegram_api import TelegramError, send_message

logger = logging.getLogger(__name__)

# Waits before retry 1, 2 and 3. After the third retry the row is "failed".
RETRY_DELAYS = [timedelta(minutes=1), timedelta(minutes=5), timedelta(minutes=15)]
# The sweeper leaves a fresh row alone this long: its first job is probably still in the queue.
SWEEP_GRACE = timedelta(seconds=60)
SWEEP_BATCH = 100

def notify_order_status(order):
    """Write the buyer's message for the new status. Buyers without Telegram get nothing (email: later)."""
    if order.user.telegram_id is None or not wants_order_updates(order.user.telegram_id):
        return None
    lang = language_for(order.user.telegram_id)
    notification = Notification.objects.create(
        user=order.user,
        order=order,
        channel=Notification.Channel.TELEGRAM,
        title=t('order', lang, number=order.number),
        body=(f"{t('status', lang)}: {t(f'status_{order.status}', lang)}\n"
              f"{t('shop', lang)}: {localized(order.shop, 'name', lang)}"),
    )
    transaction.on_commit(lambda: enqueue(notification.pk))
    return notification


def queue(title, body, user=None, **extra):
    """Write one Telegram message; it is queued after the transaction commits."""
    row = Notification.objects.create(
        user=user, channel=Notification.Channel.TELEGRAM, title=title[:200], body=body[:3500], **extra,
    )
    transaction.on_commit(lambda: enqueue(row.pk))
    return row


def mall_admins():
    return User.objects.filter(role=User.Role.ADMIN, is_active=True, telegram_id__isnull=False)


def shop_tenants(shop):
    return shop.tenants.filter(role=User.Role.TENANT, is_active=True, telegram_id__isnull=False)


def order_summary(order, lang):
    """What the shop sees: lines, total and the buyer's phone."""
    lines = [f"{t('shop', lang)}: {localized(order.shop, 'name', lang)}"]
    lines += [f"• {localized(line, 'name', lang)} × {line.quantity}" for line in order.lines.all()]
    lines.append(f"{t('total', lang)}: {t('price_fixed', lang, price=f'{order.total:,}'.replace(',', ' '))}")
    if order.has_unpriced_items:
        lines.append(t('unpriced_note', lang))
    if order.buyer_phone:
        lines.append(f"{t('phone', lang)}: {order.buyer_phone}")
    return '\n'.join(lines)


def order_buttons(order, lang):
    """What a tenant may do with the order now."""
    key = order.pk.hex
    row = []
    if order.status == 'new':
        row.append({'text': t('order_accept', lang), 'callback_data': f'oa:{key}'})
    if order.status in ('new', 'accepted'):
        row.append({'text': t('order_cancel', lang), 'callback_data': f'oc:{key}'})
    return [row] if row else []


def notify_new_order(order):
    """Tell the shop's tenants who linked Telegram. Call after the lines and the total are saved."""
    for tenant in shop_tenants(order.shop):
        lang = language_for(tenant.telegram_id)
        queue(t('new_order', lang, number=order.number), order_summary(order, lang), user=tenant, order=order,
              buttons=order_buttons(order, lang))


def notify_new_commentary(commentary):
    """Tell the shop's tenants who linked Telegram, with a button to complain. The author stays unnamed."""
    item = commentary.item
    shop = commentary.shop or (item.shop if item else None)
    if shop is None:
        return  # about the mall
    for tenant in shop_tenants(shop):
        lang = language_for(tenant.telegram_id)
        lines = [f"{t('shop', lang)}: {localized(shop, 'name', lang)}"]
        if item:
            lines.append(f"• {localized(item, 'name', lang)}")
        if commentary.rating:
            lines.append('⭐' * commentary.rating)
        lines.append(commentary.text)
        queue(t('new_comment', lang), '\n'.join(lines), user=tenant,
              buttons=[[{'text': t('complain', lang), 'callback_data': f'cm:{commentary.pk.hex}'}]])


def promotion_text(promotion, lang):
    start, end = (timezone.localtime(d) for d in (promotion.starts_at, promotion.ends_at))
    title = localized(promotion, 'title', lang)
    if promotion.discount_percent:
        title = f'{title} (-{promotion.discount_percent}%)'
    return f"🏬 {localized(promotion.shop, 'name', lang)}\n🔥 {title}\n🗓 {start:%d.%m.%Y} – {end:%d.%m.%Y}"


def promotion_fingerprint(promotion):
    """Changes when the text changes, so an admin never approves words they did not see."""
    text = promotion_text(promotion, 'uz-lat') + promotion_text(promotion, 'ru')
    return hashlib.sha256(text.encode()).hexdigest()[:8]


def approval_buttons(promotion, lang):
    key = f'{promotion.pk.hex}:{promotion_fingerprint(promotion)}'
    return [[
        {'text': t('approve', lang), 'callback_data': f'pa:{key}'},
        {'text': t('reject', lang), 'callback_data': f'pr:{key}'},
    ]]


def request_channel_approval(promotion):
    for tenant in shop_tenants(promotion.shop):
        lang = language_for(tenant.telegram_id)
        queue(t('approval_request', lang), promotion_text(promotion, lang), user=tenant,
              promotion=promotion, buttons=approval_buttons(promotion, lang))


def tell_tenants(promotion, key):
    """The channel result, to the shop's tenants."""
    for tenant in shop_tenants(promotion.shop):
        lang = language_for(tenant.telegram_id)
        queue(t(key, lang), promotion_text(promotion, lang), user=tenant)


def enqueue(notification_id):
    """Put the id on the queue. A broken Redis must not break the request: the sweeper tries later."""
    from .tasks import deliver_notification

    try:
        deliver_notification.apply_async(args=[str(notification_id)], retry=False)
    except Exception:  # noqa: BLE001 - any broker problem
        logger.warning('Could not queue notification %s; the sweeper will retry.', notification_id, exc_info=True)


def deliver(notification_id):
    """Send one pending row. Safe to call twice: the row is locked and its state is checked."""
    with transaction.atomic():
        row = (
            Notification.objects.select_for_update(skip_locked=True)
            .filter(pk=notification_id, status=Notification.Status.PENDING, next_attempt_at__lte=timezone.now())
            .first()
        )
        if row is None:
            return  # already sent or failed, not due yet, or another worker has it

        target = row.chat_id or (row.user.telegram_id if row.user else None)
        if not target:
            _fail(row, 'The user has no Telegram account linked.')
            return

        row.attempts += 1
        try:
            extra = {'buttons': row.buttons} if row.buttons else {}
            send_message(target, f'{row.title}\n{row.body}'.strip(), **extra)
        except TelegramError as error:
            if error.permanent or row.attempts > len(RETRY_DELAYS):
                _fail(row, str(error))
            else:
                row.last_error = str(error)
                row.next_attempt_at = timezone.now() + RETRY_DELAYS[row.attempts - 1]
                row.save(update_fields=['attempts', 'last_error', 'next_attempt_at'])
            return

        row.status = Notification.Status.SENT
        row.sent_at = timezone.now()
        row.last_error = ''
        row.save(update_fields=['attempts', 'status', 'sent_at', 'last_error'])
        if row.chat_id and row.promotion_id:
            _mark_posted(row.promotion_id, row.sent_at)


def _mark_posted(promotion_id, sent_at):
    changed = Promotion.objects.filter(pk=promotion_id, channel_status=Promotion.ChannelStatus.APPROVED).update(
        channel_status=Promotion.ChannelStatus.POSTED, channel_sent_at=sent_at,
    )
    if changed:
        tell_tenants(Promotion.objects.select_related('shop').get(pk=promotion_id), 'promo_posted')


def _fail(row, reason):
    row.status = Notification.Status.FAILED
    row.last_error = reason[:300]
    row.save(update_fields=['attempts', 'status', 'last_error'])
    logger.error('Notification %s failed: %s', row.pk, reason)


def requeue_due():
    """Queue again every pending Telegram row whose time passed more than SWEEP_GRACE ago."""
    ids = list(
        Notification.objects.filter(
            status=Notification.Status.PENDING,
            channel=Notification.Channel.TELEGRAM,
            next_attempt_at__lte=timezone.now() - SWEEP_GRACE,
        )
        .order_by('next_attempt_at')
        .values_list('pk', flat=True)[:SWEEP_BATCH]
    )
    for notification_id in ids:
        enqueue(notification_id)
    return len(ids)
