"""BACKEND_BRIEF part B, SMTP settings, the map zone check and the complaint button."""

import tempfile
from io import BytesIO

from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from PIL import Image

from core import bot_staff, notifications
from core.models import CartItem, Commentary, Item, Notification, Shop, Space, User
from core.orders import checkout, get_cart

from .test_catalog import make_category, make_floor, make_mall, make_shop


def png(name='photo.png'):
    buffer = BytesIO()
    Image.new('RGB', (10, 10), 'red').save(buffer, 'PNG')
    return SimpleUploadedFile(name, buffer.getvalue(), content_type='image/png')


@override_settings(MEDIA_ROOT=tempfile.mkdtemp(), ADMIN_2FA=False)
class Base(TestCase):
    def setUp(self):
        self.mall = make_mall()
        self.floor = make_floor(self.mall)
        self.floor.is_published = True
        self.floor.save()
        self.category = make_category()
        self.shop = make_shop(self.floor, self.category)
        self.shop.zone_id = 'shop-a'
        self.shop.save()
        self.tenant = User.objects.create_user('tenant', password='x', role=User.Role.TENANT, telegram_id=11)
        self.shop.tenants.add(self.tenant)
        self.buyer = User.objects.create_user(
            '+998901000001', password='x', phone='+998901000001', phone_verified=True, first_name='Ali')
        self.item = Item.objects.create(shop=self.shop, name_uz_lat='Non', name_ru='Хлеб', price=4000, image=png())

    def as_buyer(self):
        from rest_framework.test import APIClient
        client = APIClient()
        client.force_authenticate(user=self.buyer)
        return client


class ItemImageTests(Base):
    def test_image_in_shop_item_cart_and_order_answers(self):
        url = 'http://testserver/media/items/'
        shop = self.client.get(f'/api/v1/shops/{self.shop.slug}/').json()
        self.assertTrue(shop['items'][0]['image'].startswith(url))
        self.assertTrue(self.client.get(f'/api/v1/items/{self.item.pk}/').json()['image'].startswith(url))

        client = self.as_buyer()
        CartItem.objects.create(cart=get_cart(self.buyer), item=self.item, quantity=1)
        line = client.get('/api/v1/cart/').json()['shops'][0]['lines'][0]
        self.assertTrue(line['image'].startswith(url))

        order = checkout(self.buyer)[0]
        line = client.get(f'/api/v1/orders/{order.pk}/').json()['lines'][0]
        self.assertEqual(line['item_id'], str(self.item.pk))
        self.assertTrue(line['image'].startswith(url))

        self.item.delete()
        line = client.get('/api/v1/orders/').json()[0]['lines'][0]
        self.assertEqual((line['item_id'], line['image'], line['name']), (None, None, 'Non'))

    def test_item_without_image(self):
        Item.objects.filter(pk=self.item.pk).update(image='')
        self.assertIsNone(self.client.get(f'/api/v1/items/{self.item.pk}/').json()['image'])

    def test_too_large_or_not_an_image_is_rejected(self):
        field = Item._meta.get_field('image')
        with self.assertRaises(ValidationError):
            field.formfield().clean(SimpleUploadedFile('a.png', b'not an image'))
        big = png()
        big.size = 6 * 1024 * 1024
        with self.assertRaises(ValidationError):
            Item(shop=self.shop, name_uz_lat='A', name_ru='A', price=1, image=big).full_clean()


class ShopListTests(Base):
    def test_page_size_default_and_limit(self):
        for number in range(104):
            make_shop(self.floor, self.category, name=f'Shop {number:03}')
        count = lambda query: len(self.client.get(f'/api/v1/shops/{query}').json()['results'])
        self.assertEqual(count(''), 20)
        self.assertEqual(count('?page_size=50'), 50)
        self.assertEqual(count('?page_size=500'), 100)

    def test_featured_filter(self):
        other = make_shop(self.floor, self.category, name='Other')
        Shop.objects.filter(pk=other.pk).update(is_featured=True)
        results = self.client.get('/api/v1/shops/?featured=true').json()['results']
        self.assertEqual([(s['slug'], s['is_featured']) for s in results], [(other.slug, True)])
        Shop.objects.filter(pk=other.pk).update(is_active=False)
        self.assertEqual(self.client.get('/api/v1/shops/?featured=true').json()['results'], [])

    def test_tenant_cannot_feature_the_shop(self):
        self.client.force_login(self.tenant)
        page = self.client.get(f'/tenant/core/shop/{self.shop.pk}/change/')
        self.assertEqual(page.status_code, 200)
        self.assertNotContains(page, 'is_featured')


class OrderShopAddressTests(Base):
    def order_shop(self):
        return self.as_buyer().get('/api/v1/orders/').json()[0]['shop']

    def test_floor_and_zone_only_while_the_shop_is_visible(self):
        CartItem.objects.create(cart=get_cart(self.buyer), item=self.item, quantity=1)
        checkout(self.buyer)
        shop = self.order_shop()
        self.assertEqual((shop['slug'], shop['zone_id'], shop['floor']['number']), (self.shop.slug, 'shop-a', 1))

        Shop.objects.filter(pk=self.shop.pk).update(is_active=False)
        shop = self.order_shop()
        self.assertEqual((shop['slug'], shop['floor'], shop['zone_id']), (None, None, None))
        self.assertEqual(shop['name'], 'Demo shop')


class MapZoneWarningTests(Base):
    def test_upload_warns_about_zones_missing_in_the_map(self):
        Space.objects.create(floor=self.floor, zone_id='shop-b')
        admin = User.objects.create_superuser('root', 'r@example.com', 'x', role=User.Role.ADMIN)
        self.client.force_login(admin)
        floor = self.floor
        data = {
            'mall': str(self.mall.pk), 'number': 1, 'order': 0, 'is_published': 'on',
            **{f'{field}_{lang}': getattr(floor, f'{field}_{lang}') or 'x'
               for field in ('name', 'description') for lang in ('uz_lat', 'uz_cyr', 'ru', 'en')},
            'photos-TOTAL_FORMS': 0, 'photos-INITIAL_FORMS': 0,
            'map_svg': SimpleUploadedFile('map.svg', b'<svg xmlns="http://www.w3.org/2000/svg"><rect id="shop-a"/></svg>'),
        }
        response = self.client.post(f'/admin/core/floor/{floor.pk}/change/', data, follow=True)
        messages = [str(m) for m in response.context['messages']]
        self.assertIn('These zone ids are not in the map: shop-b', messages)


class ComplaintTests(Base):
    def write(self, **data):
        return self.as_buyer().post(f'/api/v1/shops/{self.shop.slug}/comments/', {'text': 'Yomon', **data}, format='json')

    def test_new_comment_reaches_the_tenant_without_the_author(self):
        self.assertEqual(self.write().status_code, 201)
        row = Notification.objects.get(user=self.tenant)
        self.assertIn('Yomon', row.body)
        self.assertNotIn('Ali', row.body)
        self.assertNotIn('998901000001', row.body)
        comment = Commentary.objects.get()
        self.assertEqual(row.buttons[0][0]['callback_data'], f'cm:{comment.pk.hex}')

    def test_only_the_shops_tenant_can_complain(self):
        self.write()
        comment = Commentary.objects.get()
        User.objects.create_user('other', password='x', role=User.Role.TENANT, telegram_id=12)
        bot_staff.complain(12, comment.pk, 'Sabab', 'uz-lat')
        comment.refresh_from_db()
        self.assertEqual(comment.complaint, '')
        bot_staff.complain(11, comment.pk, 'S' * 400, 'uz-lat')
        comment.refresh_from_db()
        self.assertEqual(len(comment.complaint), 300)
        self.assertFalse(comment.is_hidden)
