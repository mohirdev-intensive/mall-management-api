import re

from django.core import mail
from django.core.cache import cache
from django.test import override_settings
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from rest_framework.test import APITestCase
from rest_framework_simplejwt.tokens import RefreshToken

from core.models import User
from core.phone import normalize_phone
from core.tokens import email_verification_token
from django.contrib.auth.tokens import default_token_generator

PASSWORD = 'Strong-pass-2026'


class PhoneNormalizeTests(APITestCase):
    def test_accepts_common_formats(self):
        self.assertEqual(normalize_phone('+998 90 123-45-67'), '+998901234567')
        self.assertEqual(normalize_phone('00998901234567'), '+998901234567')
        self.assertEqual(normalize_phone('901234567'), '+998901234567')  # local Uzbek number

    def test_rejects_garbage(self):
        self.assertIsNone(normalize_phone('abc'))
        self.assertIsNone(normalize_phone('+12'))
        self.assertIsNone(normalize_phone(''))


class AuthTests(APITestCase):
    def setUp(self):
        cache.clear()  # the auth throttle counts per visitor; start every test from zero

    def register(self, phone='+998901234567', **extra):
        data = {'phone': phone, 'password': PASSWORD, **extra}
        return self.client.post('/api/v1/auth/register/', data, format='json')

    def test_register_creates_customer_and_logs_in(self):
        response = self.register()

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()['role'], 'customer')
        user = User.objects.get(phone='+998901234567')
        self.assertTrue(user.check_password(PASSWORD))
        self.assertFalse(user.is_verified_buyer)  # not verified yet
        access = response.json()['access']
        self.assertEqual(self.client.get('/api/v1/auth/me/', HTTP_AUTHORIZATION=f'Bearer {access}').status_code, 200)

    def test_register_ignores_role_sent_by_client(self):
        # Mass-assignment check: a visitor cannot make themselves an admin.
        response = self.register(role='admin', is_superuser=True)

        self.assertEqual(response.json()['role'], 'customer')
        self.assertFalse(User.objects.get(phone='+998901234567').is_superuser)

    def test_register_rejects_bad_phone_weak_password_and_duplicates(self):
        self.assertEqual(self.register(phone='abc').status_code, 400)
        cache.clear()
        weak = self.client.post('/api/v1/auth/register/', {'phone': '+998901234567', 'password': '12345678'}, format='json')
        self.assertEqual(weak.status_code, 400)
        cache.clear()
        self.register()
        cache.clear()
        duplicate = self.register()
        self.assertEqual(duplicate.status_code, 400)

    def test_login_with_phone_and_password(self):
        User.objects.create_user(username='+998901234567', phone='+998901234567', password=PASSWORD)

        response = self.client.post('/api/v1/auth/login/', {'phone': '+998901234567', 'password': PASSWORD}, format='json')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['phone'], '+998901234567')

    def test_login_accepts_local_number(self):
        User.objects.create_user(username='+998901234567', phone='+998901234567', password=PASSWORD)

        response = self.client.post('/api/v1/auth/login/', {'phone': '901234567', 'password': PASSWORD}, format='json')

        self.assertEqual(response.status_code, 200)

    def test_wrong_password_and_unknown_phone_give_the_same_answer(self):
        User.objects.create_user(username='+998901234567', phone='+998901234567', password=PASSWORD)

        wrong = self.client.post('/api/v1/auth/login/', {'phone': '+998901234567', 'password': 'nope'}, format='json')
        cache.clear()
        unknown = self.client.post('/api/v1/auth/login/', {'phone': '+998999999999', 'password': 'nope'}, format='json')

        self.assertEqual(wrong.status_code, 400)
        self.assertEqual(wrong.json(), unknown.json())

    def test_logout_blacklists_the_refresh_token(self):
        self.register()
        refresh_cookie = self.client.cookies['refresh_token'].value
        self.client.post('/api/v1/auth/logout/')
        # The old refresh token must not give a new access token any more.
        self.client.cookies['refresh_token'] = refresh_cookie
        response = self.client.post('/api/v1/auth/refresh/', HTTP_X_REQUESTED_WITH='XMLHttpRequest')

        self.assertEqual(response.status_code, 401)

    def test_me_requires_login(self):
        self.assertEqual(self.client.get('/api/v1/auth/me/').status_code, 401)

    def test_login_returns_access_token_and_httponly_refresh_cookie(self):
        User.objects.create_user(username='+998901234567', phone='+998901234567', password=PASSWORD)

        response = self.client.post('/api/v1/auth/login/', {'phone': '+998901234567', 'password': PASSWORD}, format='json')

        self.assertTrue(response.json()['access'])
        self.assertTrue(self.client.cookies['refresh_token']['httponly'])
        self.assertEqual(self.client.cookies['refresh_token']['path'], '/api/v1/auth/')

    def test_access_token_opens_the_api(self):
        User.objects.create_user(username='+998901234567', phone='+998901234567', password=PASSWORD)
        access = self.client.post('/api/v1/auth/login/', {'phone': '+998901234567', 'password': PASSWORD}, format='json').json()['access']

        self.client.cookies.clear()  # no cookie: only the header can authenticate
        response = self.client.get('/api/v1/auth/me/', HTTP_AUTHORIZATION=f'Bearer {access}')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['phone'], '+998901234567')

    def test_refresh_needs_the_custom_header(self):
        self.register()

        response = self.client.post('/api/v1/auth/refresh/')

        self.assertEqual(response.status_code, 403)

    def test_refresh_gives_new_access_and_rotates_the_refresh_token(self):
        self.register()
        old_refresh = self.client.cookies['refresh_token'].value

        response = self.client.post('/api/v1/auth/refresh/', HTTP_X_REQUESTED_WITH='XMLHttpRequest')

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['access'])
        self.assertNotEqual(self.client.cookies['refresh_token'].value, old_refresh)
        # Using the old refresh token again must fail (it was blacklisted at rotation).
        self.client.cookies['refresh_token'] = old_refresh
        self.assertEqual(self.client.post('/api/v1/auth/refresh/', HTTP_X_REQUESTED_WITH='XMLHttpRequest').status_code, 401)

    def test_refresh_without_cookie_is_unauthorized(self):
        response = self.client.post('/api/v1/auth/refresh/', HTTP_X_REQUESTED_WITH='XMLHttpRequest')

        self.assertEqual(response.status_code, 401)

    def test_login_is_rate_limited(self):
        statuses = [
            self.client.post('/api/v1/auth/login/', {'phone': '+998900000000', 'password': 'x'}, format='json').status_code
            for _ in range(11)
        ]

        self.assertEqual(statuses[-1], 429)


class EmailVerificationTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user(
            username='+998901111111', phone='+998901111111', password=PASSWORD, email='buyer@example.com',
        )

    def link_token(self):
        body = mail.outbox[-1].body
        match = re.search(r'uid=([^&\s]+)&token=([^\s]+)', body)
        return match.group(1), match.group(2)

    def test_link_in_email_verifies_the_email_and_allows_buying(self):
        self.client.force_authenticate(user=self.user)
        self.client.post('/api/v1/auth/email/verify/request/')
        uid, token = self.link_token()

        response = self.client.post('/api/v1/auth/email/verify/confirm/', {'uid': uid, 'token': token}, format='json')

        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.email_verified)
        self.assertTrue(self.user.is_verified_buyer)

    def test_wrong_token_is_rejected(self):
        uid = urlsafe_base64_encode(force_bytes(self.user.pk))

        response = self.client.post('/api/v1/auth/email/verify/confirm/', {'uid': uid, 'token': 'bad'}, format='json')

        self.assertEqual(response.status_code, 400)
        self.user.refresh_from_db()
        self.assertFalse(self.user.email_verified)

    def test_token_stops_working_after_the_email_changes(self):
        token = email_verification_token.make_token(self.user)
        self.user.email = 'other@example.com'
        self.user.save()

        self.assertFalse(email_verification_token.check_token(self.user, token))


class PasswordResetTests(APITestCase):
    def setUp(self):
        cache.clear()
        self.user = User.objects.create_user(
            username='+998902222222', phone='+998902222222', password=PASSWORD, email='reset@example.com',
        )

    def test_no_email_is_sent_for_an_unverified_email(self):
        self.client.post('/api/v1/auth/password/reset/', {'email': 'reset@example.com'}, format='json')

        self.assertEqual(len(mail.outbox), 0)

    def test_reset_link_changes_the_password_once(self):
        self.user.email_verified = True
        self.user.save()

        self.client.post('/api/v1/auth/password/reset/', {'email': 'reset@example.com'}, format='json')
        match = re.search(r'uid=([^&\s]+)&token=([^\s]+)', mail.outbox[-1].body)
        uid, token = match.group(1), match.group(2)
        cache.clear()
        response = self.client.post(
            '/api/v1/auth/password/reset/confirm/',
            {'uid': uid, 'token': token, 'password': 'New-strong-2026'},
            format='json',
        )
        again = self.client.post(
            '/api/v1/auth/password/reset/confirm/',
            {'uid': uid, 'token': token, 'password': 'Other-strong-2026'},
            format='json',
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(again.status_code, 400)  # a used link stops working
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password('New-strong-2026'))

    def test_reset_by_email_ends_open_sessions(self):
        self.user.email_verified = True
        self.user.save()
        old_session = RefreshToken.for_user(self.user)
        uid = urlsafe_base64_encode(force_bytes(self.user.pk))
        token = default_token_generator.make_token(self.user)

        response = self.client.post('/api/v1/auth/password/reset/confirm/',
                                    {'uid': uid, 'token': token, 'password': 'New-strong-2026'}, format='json')
        self.client.cookies['refresh_token'] = str(old_session)
        refreshed = self.client.post('/api/v1/auth/refresh/', HTTP_X_REQUESTED_WITH='fetch')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(refreshed.status_code, 401)

    def test_answer_is_the_same_for_unknown_email(self):
        response = self.client.post('/api/v1/auth/password/reset/', {'email': 'nobody@example.com'}, format='json')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(mail.outbox), 0)
