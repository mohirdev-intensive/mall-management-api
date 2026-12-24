from datetime import timedelta

from django.utils import timezone
from rest_framework.test import APITestCase
from django.test import override_settings

from core.models import TelegramLinkCode, User
from core.telegram import confirm_contact, create_link_code, receive_start_code, verify_phone

PASSWORD = 'Strong-pass-2026'
TG_ID = 555000111


class TelegramLinkTests(APITestCase):
    """The bot links a website account only when the Telegram sender owns the phone on the account."""

    def setUp(self):
        self.user = User.objects.create_user(username='+998901234567', phone='+998901234567', password=PASSWORD)

    def test_full_link_marks_phone_verified(self):
        link = create_link_code(self.user)

        self.assertTrue(receive_start_code(link.code, TG_ID))
        ok, key, code = confirm_contact(TG_ID, TG_ID, '+998901234567')

        self.user.refresh_from_db()
        self.assertTrue(ok)
        self.assertEqual(key, 'code_sent')
        self.assertFalse(self.user.phone_verified)  # not before the code is typed on the website

        self.assertTrue(verify_phone(self.user, code))
        self.user.refresh_from_db()
        self.assertTrue(self.user.phone_verified)
        self.assertEqual(self.user.telegram_id, TG_ID)
        self.assertTrue(self.user.is_verified_buyer)

    def test_someone_elses_contact_is_refused(self):
        link = create_link_code(self.user)
        receive_start_code(link.code, TG_ID)

        ok, key, code = confirm_contact(TG_ID, 999, '+998901234567')

        self.assertFalse(ok)
        self.assertEqual(key, 'contact_not_yours')

    def test_phone_must_match_the_account(self):
        link = create_link_code(self.user)
        receive_start_code(link.code, TG_ID)

        ok, key, code = confirm_contact(TG_ID, TG_ID, '+998909999999')

        self.assertFalse(ok)
        self.assertEqual(key, 'phone_mismatch')
        self.user.refresh_from_db()
        self.assertFalse(self.user.phone_verified)

    def test_expired_code_is_refused(self):
        link = create_link_code(self.user)
        link.expires_at = timezone.now() - timedelta(minutes=1)
        link.save()

        self.assertFalse(receive_start_code(link.code, TG_ID))

    def test_code_cannot_be_used_twice(self):
        link = create_link_code(self.user)
        receive_start_code(link.code, TG_ID)
        confirm_contact(TG_ID, TG_ID, '+998901234567')

        self.assertFalse(receive_start_code(link.code, TG_ID))

    def test_one_telegram_account_cannot_verify_two_users(self):
        other = User.objects.create_user(username='+998901111111', phone='+998901111111', password=PASSWORD, telegram_id=TG_ID)
        link = create_link_code(self.user)
        receive_start_code(link.code, TG_ID)

        ok, key, code = confirm_contact(TG_ID, TG_ID, '+998901234567')

        self.assertFalse(ok)
        self.assertEqual(key, 'telegram_already_used')
        self.assertIsNotNone(other.telegram_id)

    def test_website_returns_link_when_bot_is_configured(self):
        self.client.force_authenticate(user=self.user)
        with override_settings(TELEGRAM_BOT_USERNAME='mall_demo_bot'):
            response = self.client.post('/api/v1/auth/telegram/link/')

        self.assertEqual(response.status_code, 200)
        self.assertIn('https://t.me/mall_demo_bot?start=', response.json()['url'])
        self.assertEqual(TelegramLinkCode.objects.filter(user=self.user).count(), 1)

    def test_website_says_not_configured_without_bot_name(self):
        self.client.force_authenticate(user=self.user)
        with override_settings(TELEGRAM_BOT_USERNAME=''):
            response = self.client.post('/api/v1/auth/telegram/link/')

        self.assertEqual(response.status_code, 503)
