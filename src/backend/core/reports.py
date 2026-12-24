"""Scheduled messages: each tenant's daily report, and the failed-message count for mall admins."""

from datetime import datetime, time, timedelta

from django.db import transaction
from django.db.models import Count, Sum
from django.utils import timezone

from .bot_lang import language_for
from .bot_texts import t
from .models import Notification, Order, User
from .notifications import mall_admins, queue
from .serializers import localized


def report_text(day, lang, shops):
    """Orders of these shops created on that day (Tashkent time). Cancelled ones are counted, not summed."""
    start = timezone.make_aware(datetime.combine(day, time.min))
    orders = Order.objects.filter(
        shop__in=shops, created_at__gte=start, created_at__lt=start + timedelta(days=1))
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
    """Yesterday's report to every linked tenant about their own shops, once per tenant and day."""
    day = day or timezone.localdate() - timedelta(days=1)
    tenants = User.objects.filter(role=User.Role.TENANT, is_active=True, telegram_id__isnull=False)
    for tenant in tenants:
        shops = list(tenant.shops.all())
        if not shops:
            continue
        lang = language_for(tenant.telegram_id)
        title = report_title(day, lang)
        if not Notification.objects.filter(user=tenant, title=title).exists():
            queue(title, report_text(day, lang, shops), user=tenant)


@transaction.atomic
def alert_failed():
    """Tell the admins how many new messages failed. No titles or texts: they are about shops' orders."""
    admins = list(mall_admins())
    if not admins:
        return 0  # keep them for when an admin links Telegram
    failed = list(
        Notification.objects.select_for_update(skip_locked=True)
        .filter(status=Notification.Status.FAILED, alerted_at__isnull=True)
    )
    if not failed:
        return 0
    now = timezone.now()
    for admin in admins:
        lang = language_for(admin.telegram_id)
        queue(t('failed_title', lang, count=len(failed)), t('failed_where', lang), user=admin, alerted_at=now)
    Notification.objects.filter(pk__in=[row.pk for row in failed]).update(alerted_at=now)
    return len(failed)
