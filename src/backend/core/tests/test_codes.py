from datetime import timedelta
from unittest.mock import patch

from django.core import mail
from django.core.cache import cache
from django.utils import timezone
from rest_framework.test import APITestCase

from core import codes
from core.models import Item, Order, User, VerificationCode
from core.tests.test_catalog import make_category, make_floor, make_mall, make_shop

TASK = 'core.tasks.send_code_message.apply_async'
PHONE = '+998901234567'


class CodeTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user(
            username=PHONE, phone=PHONE, password='Old-pass-2026', phone_verified=True, telegram_id=77)

    def test_only_a_hash_is_stored_and_a_code_works_once(self):
        code = codes.create_code(self.user, 'checkout')

        self.assertNotIn(code, VerificationCode.objects.get().code_hash)
        self.assertIsNone(codes.use_code(self.user, 'password_reset', code))  # other purpose
        self.assertIsNotNone(codes.use_code(self.user, 'checkout', code))
        self.assertIsNone(codes.use_code(self.user, 'checkout', code))

    def test_five_wrong_tries_kill_the_code(self):
        code = codes.create_code(self.user, 'checkout')
        wrong = '000000' if code != '000000' else '111111'
        for _ in range(codes.MAX_ATTEMPTS):
            self.assertIsNone(codes.use_code(self.user, 'checkout', wrong))

        self.assertIsNone(codes.use_code(self.user, 'checkout', code))

    def test_expired_and_replaced_codes_are_refused(self):
        old = codes.create_code(self.user, 'checkout')
        new = codes.create_code(self.user, 'checkout')
        if old != new:
            self.assertIsNone(codes.use_code(self.user, 'checkout', old))
        VerificationCode.objects.update(expires_at=timezone.now() - timedelta(seconds=1))

        self.assertIsNone(codes.use_code(self.user, 'checkout', new))

    def test_verify_endpoint_links_telegram(self):
        user = User.objects.create_user(username='+998901111111', phone='+998901111111', password='Old-pass-2026')
        code = codes.create_code(user, 'verify_phone', telegram_id=88)
        self.client.force_authenticate(user)

        response = self.client.post('/api/v1/auth/telegram/verify/', {'code': code})

        self.assertEqual(response.status_code, 200)
        self.assertEqual((response.data['phone_verified'], response.data['telegram_linked']), (True, True))

    def test_password_reset_by_telegram(self):
        with patch(TASK) as task:
            asked = self.client.post('/api/v1/auth/password/reset/telegram/', {'phone': PHONE})
            unknown = self.client.post('/api/v1/auth/password/reset/telegram/', {'phone': '+998909999999'})
        code = task.call_args.kwargs['args'][1].split(': ')[1][:6]

        self.assertEqual(asked.data, unknown.data)
        task.assert_called_once()
        response = self.client.post('/api/v1/auth/password/reset/telegram/confirm/',
                                    {'phone': PHONE, 'code': code, 'password': 'New-pass-2026'})
        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('New-pass-2026'))


class CheckoutCodeTests(APITestCase):
    def setUp(self):
        cache.clear()
        floor = make_floor(make_mall())
        floor.is_published = True
        floor.save()
        shop = make_shop(floor, make_category(), name='Alpha')
        self.item = Item.objects.create(shop=shop, name_uz_lat='A', name_ru='A', price=1000, sellable_quantity=5)
        self.user = User.objects.create_user(username='b', phone=PHONE, password='x', email='b@example.com',
                                             email_verified=True)
        self.client.force_authenticate(self.user)
        self.client.post('/api/v1/cart/items/', {'item': str(self.item.pk), 'quantity': 2})

    def ask(self):
        self.assertEqual(self.client.post('/api/v1/cart/checkout/code/').data, {'channel': 'email'})
        return mail.outbox[-1].body.split(': ')[1][:6]

    def test_no_order_without_the_right_code(self):
        self.ask()

        response = self.client.post('/api/v1/cart/checkout/', {'code': 'abc'})

        self.assertEqual(response.status_code, 400)
        self.assertFalse(Order.objects.exists())
        self.assertEqual(VerificationCode.objects.get().attempts, 1)

    def test_code_survives_a_cart_problem_and_then_orders(self):
        code = self.ask()
        Item.objects.filter(pk=self.item.pk).update(sellable_quantity=1)
        self.assertEqual(self.client.post('/api/v1/cart/checkout/', {'code': code}).status_code, 400)
        Item.objects.filter(pk=self.item.pk).update(sellable_quantity=5)

        self.assertEqual(self.client.post('/api/v1/cart/checkout/', {'code': code}).status_code, 201)

    def test_asking_again_too_soon_is_refused(self):
        self.ask()

        self.assertEqual(self.client.post('/api/v1/cart/checkout/code/').status_code, 429)
