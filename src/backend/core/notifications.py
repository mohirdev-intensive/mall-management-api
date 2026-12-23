"""Bot messages: the Notification table is the source of truth (decisions 2026-12-23).

1. The event writes a "pending" row in its own transaction.
2. After commit, only the row id goes to the Redis queue.
3. The worker sends it. If anything fails, the row stays pending and is queued again.
"""

import logging
from datetime import timedelta

from django.db import transaction
from django.utils import timezone

from .models import Notification
from .telegram_api import TelegramError, send_message

logger = logging.getLogger(__name__)

# Waits before retry 1, 2 and 3. After the third retry the row is "failed".
RETRY_DELAYS = [timedelta(minutes=1), timedelta(minutes=5), timedelta(minutes=15)]
# The sweeper leaves a fresh row alone this long: its first job is probably still in the queue.
SWEEP_GRACE = timedelta(seconds=60)
SWEEP_BATCH = 100

# Uzbek (Latin) only: the buyer's bot language is not stored yet.
ORDER_STATUS_TEXT = {
    'new': 'yangi',
    'accepted': 'do‘kon qabul qildi',
    'ready': 'tayyor',
    'done': 'yakunlandi',
    'cancelled': 'bekor qilindi',
}


def notify_order_status(order):
    """Write the buyer's message for the new status. Buyers without Telegram get nothing (email: later)."""
    if order.user.telegram_id is None:
        return None
    notification = Notification.objects.create(
        user=order.user,
        order=order,
        channel=Notification.Channel.TELEGRAM,
        title=f'Buyurtma {order.number}',
        body=f'Holat: {ORDER_STATUS_TEXT.get(order.status, order.status)}\nDo‘kon: {order.shop.name_uz_lat}',
    )
    transaction.on_commit(lambda: enqueue(notification.pk))
    return notification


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

        if row.user is None or row.user.telegram_id is None:
            _fail(row, 'The user has no Telegram account linked.')
            return

        row.attempts += 1
        try:
            send_message(row.user.telegram_id, f'{row.title}\n{row.body}'.strip())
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
