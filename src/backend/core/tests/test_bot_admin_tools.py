from datetime import timedelta

from django.test import override_settings
from django.utils import timezone

from core import bot_staff, reports
from core.models import Notification, Order

from .test_bot_staff import ADMIN, BUYER, TENANT, StaffTestCase


class ReportTests(StaffTestCase):
    def order(self, number, total, **extra):
        return Order.objects.create(number=number, user=self.buyer, shop=self.shop, total=total, **extra)

    def test_report_counts_the_day_and_skips_cancelled_sums(self):
        self.order('A1', 1000)
        self.order('A2', 7000, status=Order.Status.CANCELLED)
        old = self.order('A3', 500)
        Order.objects.filter(pk=old.pk).update(created_at=timezone.now() - timedelta(days=3))

        text = bot_staff.today_report(TENANT, 'en').text

        self.assertIn('Orders: 1', text)
        self.assertIn('Cancelled: 1', text)
        self.assertIn('Total: 1 000 UZS', text)
        self.assertIn('Shop1 en: 1', text)
        self.assertIn('Not found', bot_staff.today_report(ADMIN, 'en').text)

    def test_scheduled_report_goes_to_each_tenant_once_and_not_to_the_admin(self):
        reports.send_daily_report()
        reports.send_daily_report()
        self.assertEqual([row.user for row in Notification.objects.all()], [self.tenant])


class FailedAlertTests(StaffTestCase):
    def failed_row(self, **extra):
        return Notification.objects.create(
            user=self.buyer, channel='telegram', title='Order M1', status='failed', last_error='blocked', **extra)

    def test_each_failure_is_reported_once_and_a_failed_alert_is_not_reported(self):
        self.failed_row()
        self.assertEqual(reports.alert_failed(), 1)
        alert = Notification.objects.get(user=self.admin)
        self.assertNotIn('M1', alert.title + alert.body)  # nothing about shops' orders
        self.assertNotIn('blocked', alert.body)
        Notification.objects.filter(pk=alert.pk).update(status='failed')
        self.assertEqual(reports.alert_failed(), 0)

    def test_without_an_admin_nothing_is_lost(self):
        self.admin.telegram_id = None
        self.admin.save()
        row = self.failed_row()
        self.assertEqual(reports.alert_failed(), 0)
        row.refresh_from_db()
        self.assertIsNone(row.alerted_at)


@override_settings(TELEGRAM_CHANNEL_ID='@mall_channel')
class NewsTests(StaffTestCase):
    def test_preview_then_post_once(self):
        preview = bot_staff.news_preview(ADMIN, ' Sale on Friday ', 'en')
        self.assertEqual((preview.text, preview.rows[0][0].data), ('Sale on Friday', 'ny'))
        self.assertFalse(Notification.objects.exists())

        bot_staff.publish_news(ADMIN, preview.text, 'en')
        bot_staff.publish_news(ADMIN, preview.text, 'en')

        self.assertEqual(Notification.objects.get().chat_id, '@mall_channel')

    def test_only_an_admin(self):
        for user_id in (TENANT, BUYER):
            self.assertEqual(bot_staff.news_preview(user_id, 'x', 'en').rows, [])
            bot_staff.publish_news(user_id, 'x', 'en')
        self.assertFalse(Notification.objects.exists())
