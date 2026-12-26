from io import StringIO
from unittest.mock import patch

from django.core.management import call_command
from django.test import TestCase, override_settings
from django_otp.oath import totp
from django_otp.plugins.otp_totp.models import TOTPDevice

from config.settings import env_on_unless_zero
from core.models import User


def code_of(device):
    return f'{totp(device.bin_key, device.step, device.t0, device.digits):06d}'


@override_settings(ADMIN_2FA=True)
class AdminTwoFactorTests(TestCase):
    """A password alone opens neither /admin/ nor /tenant/."""

    PASSWORD = 'x-test-pass-123'

    @classmethod
    def setUpTestData(cls):
        cls.admin = User.objects.create_user(username='admin', password=cls.PASSWORD, role=User.Role.ADMIN)
        cls.tenant = User.objects.create_user(username='tenant', password=cls.PASSWORD, role=User.Role.TENANT)

    def sign_in(self, site, username):
        return self.client.post(f'/{site}/login/?next=/{site}/',
                                {'username': username, 'password': self.PASSWORD, 'next': f'/{site}/'}, follow=True)

    def test_password_alone_leads_to_the_code_page(self):
        for site, username in (('admin', 'admin'), ('tenant', 'tenant')):
            answer = self.sign_in(site, username)
            self.assertEqual(answer.request['PATH_INFO'], f'/{site}/2fa/')
            self.assertContains(answer, 'Skaner ishlamasa')  # first time: QR code
            self.assertEqual(self.client.get(f'/{site}/').status_code, 302)
            self.assertEqual(self.client.get(f'/{site}/telegram/').status_code, 302)
            self.client.logout()

    def test_correct_code_opens_the_site_and_the_qr_is_not_shown_again(self):
        self.sign_in('admin', 'admin')
        device = TOTPDevice.objects.get(user=self.admin)
        answer = self.client.post('/admin/2fa/', {'code': code_of(device), 'next': '/admin/'})
        self.assertRedirects(answer, '/admin/')
        device.refresh_from_db()
        self.assertTrue(device.confirmed)

        self.client.logout()
        self.assertNotContains(self.sign_in('admin', 'admin'), 'Skaner ishlamasa')

    def test_wrong_code_does_not_open(self):
        self.sign_in('tenant', 'tenant')
        right = code_of(TOTPDevice.objects.get(user=self.tenant))
        wrong = f'{(int(right) + 500000) % 1000000:06d}'
        answer = self.client.post('/tenant/2fa/', {'code': wrong, 'next': '/tenant/'})
        self.assertContains(answer, 'Kod xato')
        self.assertEqual(self.client.get('/tenant/').status_code, 302)

    def test_the_code_page_can_be_left_without_the_phone(self):
        for site, username in (('admin', 'admin'), ('tenant', 'tenant')):
            self.assertContains(self.sign_in(site, username), 'action="logout/"')
            self.assertEqual(self.client.get(f'/{site}/2fa/logout/').status_code, 405)
            self.assertRedirects(self.client.post(f'/{site}/2fa/logout/'), f'/{site}/login/', fetch_redirect_response=False)
            self.assertNotIn('_auth_user_id', self.client.session)

    def test_only_zero_turns_the_second_step_off(self):
        for value, expected in (('', True), ('1', True), ('0', False)):
            with patch.dict('os.environ', {'DJANGO_ADMIN_2FA': value}):
                self.assertIs(env_on_unless_zero('DJANGO_ADMIN_2FA'), expected)

    def test_next_cannot_point_to_another_site(self):
        self.sign_in('admin', 'admin')
        device = TOTPDevice.objects.get(user=self.admin)
        answer = self.client.post('/admin/2fa/', {'code': code_of(device), 'next': 'https://evil.example/'})
        self.assertRedirects(answer, '/admin/')

    def test_other_role_gets_no_code_page(self):
        self.client.force_login(self.tenant)
        self.assertEqual(self.client.get('/admin/2fa/').status_code, 302)
        self.assertFalse(TOTPDevice.objects.exists())

    def test_reset_command_removes_the_device(self):
        TOTPDevice.objects.create(user=self.admin, name='default')
        call_command('reset_2fa', 'admin', stdout=StringIO())
        self.assertFalse(TOTPDevice.objects.exists())
