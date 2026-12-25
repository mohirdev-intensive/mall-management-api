"""The mall admin works for the mall; a shop is run by its tenants (decisions 2026-12-25)."""

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from core.models import Commentary, News, Shop, User

from .bot_data import make_item, make_shop


class RoleBoundaryTests(TestCase):
    def setUp(self):
        self.shop = make_shop(1)
        self.item = make_item(self.shop)
        self.admin = User.objects.create(username='adm', role=User.Role.ADMIN)
        self.tenant = User.objects.create(username='ten', role=User.Role.TENANT)
        self.customer = User.objects.create(username='cus', phone='+998901112233')
        self.shop.tenants.add(self.tenant)
        self.client.force_login(self.admin)

    def test_mall_admin_cannot_reach_items_promotions_or_orders(self):
        for name in ('item', 'promotion', 'order', 'notification'):
            self.assertEqual(self.client.get(reverse(f'mall_admin:core_{name}_changelist')).status_code, 403, name)

    def test_mall_admin_changes_only_what_the_mall_decides_about_a_shop(self):
        url = reverse('mall_admin:core_shop_change', args=[self.shop.pk])
        page = self.client.get(url)
        self.assertEqual(set(page.context['adminform'].form.fields), {'floor', 'zone_id', 'category', 'tenants', 'is_active', 'is_featured'})
        self.assertEqual(page.context['inline_admin_formsets'], [])

        self.client.post(url, {'floor': self.shop.floor_id, 'category': self.shop.category_id,
                               'tenants': [self.tenant.pk], 'phone': '999', 'description_ru': 'hacked'})
        self.shop.refresh_from_db()
        self.assertEqual((self.shop.phone, self.shop.is_active), ('', False))  # the rent ended, texts untouched
        self.assertEqual(self.shop.description_ru, 'Text ru')

    def test_a_shop_opened_by_the_mall_waits_for_its_tenant(self):
        data = {f'name_{s}': 'New' for s in ('uz_lat', 'uz_cyr', 'ru', 'en')}
        data.update(floor=self.shop.floor_id, category=self.shop.category_id, tenants=[self.tenant.pk], is_active='on')
        self.client.post(reverse('mall_admin:core_shop_add'), data)
        self.assertEqual(Shop.objects.get(name_ru='New').status, 'draft')

    def test_publishing_needs_the_description_in_four_languages(self):
        self.shop.description_en = ''
        with self.assertRaisesMessage(Exception, '4 languages'):
            self.shop.full_clean()

    def test_mall_admin_sees_only_tenant_accounts_and_creates_only_tenants(self):
        page = self.client.get(reverse('mall_admin:core_user_changelist'))
        self.assertEqual({u.username for u in page.context['cl'].queryset}, {'adm', 'ten'})

        self.client.post(reverse('mall_admin:core_user_add'), {
            'username': 'new', 'password1': 'Uzun-parol-123', 'password2': 'Uzun-parol-123', 'usable_password': 'true'})
        self.assertEqual(User.objects.get(username='new').role, 'tenant')

        url = reverse('mall_admin:core_user_change', args=[self.tenant.pk])
        self.client.post(url, {'username': 'ten', 'is_superuser': 'on', 'role': 'admin', 'is_active': 'on'})
        self.tenant.refresh_from_db()
        self.assertEqual((self.tenant.is_superuser, self.tenant.role), (False, 'tenant'))

    def test_mall_admin_sees_comments_about_the_mall_only(self):
        Commentary.objects.create(author=self.customer, mall=self.shop.floor.mall, text='About the mall')
        about_shop = Commentary.objects.create(author=self.customer, shop=self.shop, text='About the shop')
        page = self.client.get(reverse('mall_admin:core_commentary_changelist'))
        self.assertEqual([c.text for c in page.context['cl'].queryset], ['About the mall'])
        self.client.post(reverse('mall_admin:core_commentary_change', args=[about_shop.pk]), {'is_hidden': 'on'})
        about_shop.refresh_from_db()
        self.assertFalse(about_shop.is_hidden)

    def test_tenant_complains_and_only_the_superuser_hides(self):
        comment = Commentary.objects.create(author=self.customer, shop=self.shop, text='Bad words')
        self.client.force_login(self.tenant)
        self.client.post(reverse('tenant_admin:core_commentary_change', args=[comment.pk]),
                         {'reply': '', 'complaint': 'Insult', 'is_hidden': 'on'})
        comment.refresh_from_db()
        self.assertEqual((comment.complaint, comment.is_hidden), ('Insult', False))

        self.client.force_login(User.objects.create_superuser(username='root', email='', password='x-test-pass-123'))
        page = self.client.get(reverse('mall_admin:core_commentary_changelist'))
        self.assertContains(page, 'Insult')

    def test_mall_news_and_photos_are_public(self):
        mall = self.shop.floor.mall
        texts = {'title_uz_lat': 'Yangi', 'title_ru': 'Новость', 'text_uz_lat': 'a', 'text_ru': 'б'}
        News.objects.create(mall=mall, **texts)
        News.objects.create(mall=mall, is_published=False, **texts)
        News.objects.create(mall=mall, published_at=timezone.now() + timezone.timedelta(days=1), **texts)
        mall.photos.create(image='mall/photos/a.jpg')

        news = self.client.get('/api/v1/news/?lang=ru').json()

        self.assertEqual((news['count'], news['results'][0]['title']), (1, 'Новость'))
        self.assertIn('/media/mall/photos/a.jpg', self.client.get('/api/v1/mall/').json()['photos'][0])
