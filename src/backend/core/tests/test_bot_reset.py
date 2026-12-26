"""Password reset through the bot: the login page links to /start reset."""

from datetime import timedelta

from django.test import TestCase
from django.utils import timezone
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from rest_framework_simplejwt.tokens import RefreshToken

from core import telegram
from core.models import User, VerificationCode
from core.tokens import email_verification_token

PHONE = '+998901112233'
NEW = 'Brand-new-pass-2026'


class BotResetTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(PHONE, phone=PHONE, password='Old-pass-2026', email='a@example.com')

    def ask(self, telegram_id=7, contact_id=7, phone='998901112233'):
        telegram.start_reset(telegram_id, 'uz-lat')
        return telegram.reset_contact(telegram_id, contact_id, phone)

    def confirm(self, code, password=NEW, phone=PHONE):
        return self.client.post('/api/v1/auth/password/reset/telegram/confirm/',
                                {'phone': phone, 'code': code, 'password': password}, content_type='application/json')

    def test_unlinked_customer_gets_a_code_and_a_new_password(self):
        old_session = RefreshToken.for_user(self.user)
        key, code = self.ask()
        self.assertEqual(key, 'reset_code')
        self.assertEqual(self.confirm(code).status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(NEW))
        self.assertEqual((self.user.phone_verified, self.user.telegram_id), (True, 7))
        # The phone was never proven before, so the never-verified e-mail cannot be a second way in.
        self.assertEqual((self.user.email, self.user.email_verified), ('', False))
        self.client.cookies['refresh_token'] = str(old_session)
        answer = self.client.post('/api/v1/auth/refresh/', HTTP_X_REQUESTED_WITH='fetch')
        self.assertEqual(answer.status_code, 401)
        self.assertEqual(self.confirm(code).status_code, 400)  # works once

    def test_a_verified_customer_keeps_the_email(self):
        User.objects.filter(pk=self.user.pk).update(phone_verified=True, email_verified=True)
        self.confirm(self.ask()[1])
        self.user.refresh_from_db()
        self.assertEqual((self.user.email, self.user.email_verified), ('a@example.com', True))

    def test_a_verified_email_stays_but_is_no_longer_a_way_in(self):
        User.objects.filter(pk=self.user.pk).update(email_verified=True)
        self.user.refresh_from_db()
        uid = urlsafe_base64_encode(force_bytes(self.user.pk))
        # A verification link made before the address was ever confirmed.
        self.user.email_verified = False
        old_link = email_verification_token.make_token(self.user)
        answer = self.confirm(self.ask()[1])
        self.assertTrue(answer.json()['email_unverified'])
        self.user.refresh_from_db()
        self.assertEqual((self.user.email, self.user.email_verified), ('a@example.com', False))
        used = self.client.post('/api/v1/auth/email/verify/confirm/', {'uid': uid, 'token': old_link},
                                content_type='application/json')
        self.assertEqual(used.status_code, 400)

    def test_contact_shared_again_after_the_wait_gets_a_code(self):
        self.ask()
        self.assertEqual(self.ask(), ('reset_wait', None))
        VerificationCode.objects.update(created_at=timezone.now() - timedelta(minutes=2))
        self.assertEqual(telegram.reset_contact(7, 7, PHONE)[0], 'reset_code')

    def test_someone_elses_contact_unknown_number_and_staff_get_no_code(self):
        self.assertEqual(self.ask(contact_id=8), ('contact_not_yours', None))
        self.assertEqual(self.ask(phone='998900000000'), ('reset_no_account', None))
        User.objects.filter(pk=self.user.pk).update(role=User.Role.TENANT)
        self.assertEqual(self.ask(), ('reset_no_account', None))

    def test_without_start_reset_a_contact_is_not_a_reset(self):
        self.assertIsNone(telegram.reset_contact(7, 7, PHONE))
        self.ask()
        self.assertIsNone(telegram.reset_contact(7, 7, PHONE))  # one contact per request

    def test_second_code_within_a_minute_is_refused(self):
        self.ask()
        self.assertEqual(self.ask(), ('reset_wait', None))

    def test_weak_password_answers_the_same_for_unknown_phones(self):
        self.assertEqual(self.confirm('000000', password='1').status_code, 400)
        self.assertIn('password', self.confirm('000000', password='1', phone='+998900000000').json())
