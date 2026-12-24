from django.test import TestCase

from core.models import Item, Shop, User
from core.tests.test_catalog import make_category, make_floor, make_mall, make_shop

PASSWORD = 'x-test-pass-123'


class TenantScopeTests(TestCase):
    """A tenant sees and changes only the shops they are linked to.

    This is the most important safety rule in the admin: one tenant must never
    see or edit another tenant's shop or products.
    """

    @classmethod
    def setUpTestData(cls):
        mall = make_mall()
        floor = make_floor(mall)
        category = make_category()
        cls.shop_a = make_shop(floor, category, name='Alpha shop')
        cls.shop_b = make_shop(floor, category, name='Beta shop')
        cls.tenant_a = User.objects.create_user(username='tenant_a', password=PASSWORD, role=User.Role.TENANT)
        cls.tenant_b = User.objects.create_user(username='tenant_b', password=PASSWORD, role=User.Role.TENANT)
        cls.shop_a.tenants.add(cls.tenant_a)
        cls.shop_b.tenants.add(cls.tenant_b)
        cls.item_a = Item.objects.create(shop=cls.shop_a, name_uz_lat='Alpha item', name_ru='Альфа', price=1000)
        cls.item_b = Item.objects.create(shop=cls.shop_b, name_uz_lat='Beta item', name_ru='Бета', price=2000)
        cls.admin = User.objects.create_user(username='boss', password=PASSWORD, role=User.Role.ADMIN)

    def test_tenant_list_shows_only_own_shop(self):
        self.client.force_login(self.tenant_a)

        response = self.client.get('/tenant/core/shop/')

        self.assertContains(response, 'Alpha shop')
        self.assertNotContains(response, 'Beta shop')

    def test_tenant_cannot_open_another_tenants_shop(self):
        self.client.force_login(self.tenant_a)

        response = self.client.get(f'/tenant/core/shop/{self.shop_b.pk}/change/', follow=True)

        # Django treats the row as "does not exist" for this user: back to the list, no data shown.
        self.assertRedirects(response, '/tenant/')
        self.assertNotContains(response, 'Beta shop')

    def test_tenant_cannot_open_another_tenants_item(self):
        self.client.force_login(self.tenant_a)

        response = self.client.get(f'/tenant/core/item/{self.item_b.pk}/change/', follow=True)

        self.assertRedirects(response, '/tenant/')
        self.assertNotContains(response, 'Beta item')

    def test_item_list_shows_only_own_items(self):
        self.client.force_login(self.tenant_a)

        response = self.client.get('/tenant/core/item/')

        self.assertContains(response, 'Alpha item')
        self.assertNotContains(response, 'Beta item')

    def test_tenant_cannot_create_a_shop(self):
        self.client.force_login(self.tenant_a)

        response = self.client.get('/tenant/core/shop/add/')

        self.assertEqual(response.status_code, 403)

    def test_tenant_cannot_see_models_not_on_tenant_site(self):
        # Notifications are not registered on the tenant site at all.
        self.client.force_login(self.tenant_a)

        response = self.client.get('/tenant/core/notification/')

        self.assertEqual(response.status_code, 404)

    def test_tenant_cannot_use_mall_admin(self):
        self.client.force_login(self.tenant_a)

        response = self.client.get('/admin/core/shop/')

        self.assertEqual(response.status_code, 302)

    def test_item_form_offers_only_own_shops(self):
        self.client.force_login(self.tenant_a)

        response = self.client.get('/tenant/core/item/add/')

        shop_choices = [str(s) for s in response.context['adminform'].form.fields['shop'].queryset]
        self.assertEqual(shop_choices, ['Alpha shop'])

    def test_admin_role_sees_all_shops_on_tenant_site(self):
        self.client.force_login(self.admin)

        response = self.client.get('/tenant/core/shop/')

        self.assertContains(response, 'Alpha shop')
        self.assertContains(response, 'Beta shop')

    def test_tenant_shop_form_hides_mall_controlled_fields(self):
        # Tenants may edit contacts and texts, not floor, category, status or other tenants.
        self.client.force_login(self.tenant_a)

        response = self.client.get(f'/tenant/core/shop/{self.shop_a.pk}/change/')

        for field in ('floor', 'category', 'status', 'is_active', 'tenants'):
            self.assertNotIn(f'name="{field}"', response.content.decode())
        self.assertIn('name="phone"', response.content.decode())
