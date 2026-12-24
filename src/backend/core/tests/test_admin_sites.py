from django.test import TestCase

from core.models import User


class AdminSiteAccessTests(TestCase):
    """Who may open /admin/ (mall admin) and /tenant/ (tenant console).

    A customer must never reach either site. A tenant reaches only /tenant/.
    A mall admin reaches only /admin/: shops are run by their tenants.
    """

    PASSWORD = 'x-test-pass-123'

    @classmethod
    def setUpTestData(cls):
        cls.customer = User.objects.create_user(username='customer', password=cls.PASSWORD)
        cls.tenant = User.objects.create_user(username='tenant', password=cls.PASSWORD, role=User.Role.TENANT)
        cls.admin = User.objects.create_user(username='admin', password=cls.PASSWORD, role=User.Role.ADMIN)

    def test_anonymous_user_is_sent_to_login_on_both_sites(self):
        self.assertEqual(self.client.get('/admin/').status_code, 302)
        self.assertEqual(self.client.get('/tenant/').status_code, 302)

    def test_customer_cannot_open_either_site(self):
        self.client.force_login(self.customer)

        self.assertEqual(self.client.get('/admin/').status_code, 302)
        self.assertEqual(self.client.get('/tenant/').status_code, 302)

    def test_tenant_opens_tenant_console_only(self):
        self.client.force_login(self.tenant)

        self.assertEqual(self.client.get('/tenant/').status_code, 200)
        self.assertEqual(self.client.get('/admin/').status_code, 302)

    def test_mall_admin_opens_mall_admin_only(self):
        self.client.force_login(self.admin)

        self.assertEqual(self.client.get('/admin/').status_code, 200)
        self.assertEqual(self.client.get('/tenant/').status_code, 302)

    def test_user_list_is_only_on_mall_admin_site(self):
        self.client.force_login(self.admin)
        self.assertEqual(self.client.get('/admin/core/user/').status_code, 200)

        self.client.force_login(self.tenant)
        self.assertEqual(self.client.get('/tenant/core/user/').status_code, 404)
