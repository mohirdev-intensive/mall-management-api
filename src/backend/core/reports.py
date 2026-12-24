"""Messages the mall admins get on a schedule: the daily report and failed-message alerts."""

from datetime import datetime, time, timedelta

from django.db import transaction
from django.db.models import Count, Sum
from django.utils import timezone

from .bot_lang import language_for
from .bot_texts import t
from .models import Notification, Order
from .notifications import mall_admins, queue
from .serializers import localized

ERRORS_SHOWN = 3


def report_text(day, lang):
    """Orders created on that day (Tashkent time). Cancelled orders are counted but not summed."""
    start = timezone.make_aware(datetime.combine(day, time.min))
    orders = Order.objects.filter(created_at__gte=start, created_at__lt=start + timedelta(days=1))
    good = orders.exclude(status=Order.Status.CANCELLED)

    def money(value):
        return t('price_fixed', lang, price=f'{value or 0:,}'.replace(',', ' '))

    lines = [
        f"{t('report_orders', lang)}: {good.count()}",
        f"{t('report_cancelled', lang)}: {orders.count() - good.count()}",
        f"{t('total', lang)}: {money(good.aggregate(s=Sum('total'))['s'])}",
    ]
    shops = {o.shop_id: o.shop for o in good.select_related('shop')}
    for row in good.values('shop').annotate(n=Count('pk'), s=Sum('total')).order_by('-s', 'shop'):
        lines.append(f"• {localized(shops[row['shop']], 'name', lang)}: {row['n']} — {money(row['s'])}")
    return '\n'.join(lines)


def report_title(day, lang):
    return t('report_title', lang, date=f'{day:%d.%m.%Y}')


def send_daily_report(day=None):
    """Yesterday's report to every linked mall admin, once per admin and day."""
    day = day or timezone.localdate() - timedelta(days=1)
    for admin in mall_admins():
        lang = language_for(admin.telegram_id)
        title = report_title(day, lang)
        if not Notification.objects.filter(user=admin, title=title).exists():
            queue(title, report_text(day, lang), user=admin)


@transaction.atomic
def alert_failed():
    """Tell the admins about failed messages not reported yet. Returns how many were reported."""
    admins = list(mall_admins())
    if not admins:
        return 0  # keep them for when an admin links Telegram
    failed = list(
        Notification.objects.select_for_update(skip_locked=True)
        .filter(status=Notification.Status.FAILED, alerted_at__isnull=True)
        .order_by('-created_at')
    )
    if not failed:
        return 0
    now = timezone.now()
    for admin in admins:
        lang = language_for(admin.telegram_id)
        lines = [f'• {row.title}: {row.last_error}' for row in failed[:ERRORS_SHOWN]]
        lines.append(t('failed_where', lang))
        queue(t('failed_title', lang, count=len(failed)), '\n'.join(lines), user=admin, alerted_at=now)
    Notification.objects.filter(pk__in=[row.pk for row in failed]).update(alerted_at=now)
    return len(failed)
