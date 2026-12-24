from datetime import timedelta
from unittest.mock import patch

from django.test import TestCase
from django.utils import timezone

from core import notifications
from core.models import Notification, Order, User
from core.telegram_api import TelegramError
from core.tests.test_catalog import make_category, make_floor, make_mall, make_shop

TASK = 'core.tasks.deliver_notification.apply_async'
SEND = 'core.notifications.send_message'


class NotificationTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.shop = make_shop(make_floor(make_mall()), make_category(), name='Alpha')
        cls.buyer = User.objects.create_user(username='b', phone='+998901000001', telegram_id=555)

    def make_order(self, user=None):
        return Order.objects.create(number='M1', user=user or self.buyer, shop=self.shop, total=1000)

    def make_row(self, **extra):
        return Notification.objects.create(user=self.buyer, channel='telegram', title='T', body='B', **extra)


class OrderStatusMessageTests(NotificationTestCase):
    def change_status(self, order, status):
        order.status = status
        with patch(TASK) as task, self.captureOnCommitCallbacks(execute=True):
            order.save()
        return task

    def test_status_change_writes_a_row_and_queues_only_its_id(self):
        task = self.change_status(self.make_order(), 'accepted')

        row = Notification.objects.get()
        self.assertEqual((row.status, row.user, row.order.number), ('pending', self.buyer, 'M1'))
        self.assertIn('qabul qildi', row.body)
        task.assert_called_once_with(args=[str(row.pk)], retry=False)

    def test_new_order_and_unchanged_status_write_nothing(self):
        order = self.make_order()
        order.save()

        self.assertFalse(Notification.objects.exists())

    def test_buyer_without_telegram_gets_no_row(self):
        other = User.objects.create_user(username='c', phone='+998901000002')

        self.change_status(self.make_order(other), 'ready')

        self.assertFalse(Notification.objects.exists())

    def test_broken_redis_does_not_break_the_status_change(self):
        order = self.make_order()
        order.status = 'ready'
        with patch(TASK, side_effect=OSError('redis down')), self.assertLogs('core.notifications', 'WARNING'):
            with self.captureOnCommitCallbacks(execute=True):
                order.save()

        self.assertEqual(Notification.objects.get().status, 'pending')


class DeliveryTests(NotificationTestCase):
    def deliver(self, row, **send):
        with patch(SEND, **send) as mock:
            notifications.deliver(row.pk)
        row.refresh_from_db()
        return mock

    def test_sent_once(self):
        row = self.make_row()
        first = self.deliver(row)
        second = self.deliver(row)

        first.assert_called_once_with(555, 'T\nB')
        second.assert_not_called()
        self.assertEqual((row.status, row.attempts), ('sent', 1))
        self.assertIsNotNone(row.sent_at)

    def test_three_retries_with_growing_delay_then_failed(self):
        row = self.make_row()
        error = {'side_effect': TelegramError('Telegram answered 500.')}
        for delay in notifications.RETRY_DELAYS:
            before = timezone.now()
            self.deliver(row, **error)
            self.assertEqual(row.status, 'pending')
            self.assertGreaterEqual(row.next_attempt_at, before + delay)
            self.deliver(row, **error).assert_not_called()  # not due yet
            Notification.objects.filter(pk=row.pk).update(next_attempt_at=timezone.now())

        with self.assertLogs('core.notifications', 'ERROR'):
            self.deliver(row, **error)

        self.assertEqual((row.status, row.attempts), ('failed', 4))

    def test_blocked_bot_fails_at_once(self):
        row = self.make_row()
        with self.assertLogs('core.notifications', 'ERROR'):
            self.deliver(row, side_effect=TelegramError('Telegram answered 403.', permanent=True))

        self.assertEqual((row.status, row.attempts, row.last_error), ('failed', 1, 'Telegram answered 403.'))

    def test_sweeper_queues_only_old_pending_rows(self):
        old = timezone.now() - timedelta(minutes=5)
        due = self.make_row(next_attempt_at=old)
        self.make_row()  # fresh: its first job is still in the queue
        self.make_row(next_attempt_at=old, status='sent')
        self.make_row(next_attempt_at=timezone.now() + timedelta(minutes=5))  # waiting for a retry

        with patch(TASK) as task:
            count = notifications.requeue_due()

        self.assertEqual(count, 1)
        task.assert_called_once_with(args=[str(due.pk)], retry=False)


class TelegramErrorTests(TestCase):
    def test_http_error_message_does_not_contain_the_token(self):
        import urllib.error

        from core import telegram_api

        error = urllib.error.HTTPError('https://api.telegram.org/botSECRET123/sendMessage', 403, 'Forbidden', {}, None)
        with patch.dict('os.environ', {'TELEGRAM_BOT_TOKEN': 'SECRET123'}), \
                patch('urllib.request.urlopen', side_effect=error):
            with self.assertRaises(TelegramError) as caught:
                telegram_api.send_message(1, 'x')

        self.assertTrue(caught.exception.permanent)
        self.assertNotIn('SECRET123', str(caught.exception))
