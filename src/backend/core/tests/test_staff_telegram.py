from django.test import TestCase, override_settings
from django.urls import reverse

from core.models import User
from core.telegram import staff_link_code


@override_settings(TELEGRAM_BOT_USERNAME='mall_bot')
class StaffTelegramLinkTests(TestCase):
    def setUp(self):
        self.tenant = User.objects.create(username='ten', role=User.Role.TENANT)
        self.admin = User.objects.create(username='adm', role=User.Role.ADMIN)
        self.client.force_login(self.tenant)
        self.page = reverse('tenant_admin:telegram')

    def start_code(self):
        url = self.client.post(self.page, {'action': 'link'}).context['link_url']
        return url.split('?start=')[1]

    def linked_id(self):
        return User.objects.get(pk=self.tenant.pk).telegram_id

    def test_tenant_links_their_own_telegram_with_the_code(self):
        key, code = staff_link_code(self.start_code(), 555)
        self.assertEqual(key, 'code_sent')
        self.assertIsNone(self.linked_id())  # nothing changes until the code is typed
        self.client.post(self.page, {'action': 'verify', 'code': code})
        self.assertEqual(self.linked_id(), 555)
        self.assertFalse(User.objects.get(pk=self.tenant.pk).phone_verified)
        self.client.post(self.page, {'action': 'unlink'})
        self.assertIsNone(self.linked_id())

    def test_wrong_code_customer_link_and_taken_account(self):
        start = self.start_code()
        _, code = staff_link_code(start, 555)
        self.client.post(self.page, {'action': 'verify', 'code': '000000' if code != '000000' else '111111'})
        self.assertIsNone(self.linked_id())
        self.assertIsNone(staff_link_code(start, 556))  # a link works once
        User.objects.create(username='cus', telegram_id=777)
        self.assertEqual(staff_link_code(self.start_code(), 777), ('telegram_already_used', None))

    def test_mall_admin_cannot_set_a_tenants_telegram_id(self):
        self.client.force_login(self.admin)
        url = reverse('mall_admin:core_user_change', args=[self.tenant.pk])
        self.assertNotIn('telegram_id', self.client.get(url).context['adminform'].form.fields)
        self.client.post(url, {'username': 'ten', 'is_active': 'on', 'telegram_id': '999'})
        self.assertIsNone(self.linked_id())

    def test_each_site_has_the_page_for_its_own_role_only(self):
        self.assertContains(self.client.get('/tenant/'), self.page)
        self.assertEqual(self.client.get('/admin/telegram/').status_code, 302)
        self.client.force_login(self.admin)
        self.assertContains(self.client.get('/admin/telegram/'), 'Telegram hali bog‘lanmagan')
        self.assertEqual(self.client.get(self.page).status_code, 302)
