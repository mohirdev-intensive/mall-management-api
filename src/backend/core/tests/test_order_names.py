from rest_framework.test import APITestCase

from core import codes
from core.models import Item, Order, OrderItem, User
from core.tests.test_catalog import make_category, make_floor, make_mall, make_shop

PASSWORD = 'Strong-pass-2026'


class OrderNameTests(APITestCase):
    """An order keeps the item name in all 4 languages, and the buyer sees their own language."""

    def setUp(self):
        mall = make_mall()
        floor = make_floor(mall)
        floor.is_published = True
        floor.save()
        shop = make_shop(floor, make_category(), name='Alpha')
        self.shirt = Item.objects.create(
            shop=shop, name_uz_lat='Ko‘ylak', name_uz_cyr='Кўйлак', name_ru='Рубашка', name_en='Shirt',
            price=150000, sellable_quantity=5,
        )
        self.buyer = User.objects.create_user(
            username='+998901000001', phone='+998901000001', password=PASSWORD, phone_verified=True,
        )
        self.client.force_authenticate(user=self.buyer)
        self.client.post('/api/v1/cart/items/', {'item': str(self.shirt.pk), 'quantity': 1}, format='json')
        self.client.post('/api/v1/cart/checkout/', {'code': codes.create_code(self.client.handler._force_user, 'checkout')})
        self.order = Order.objects.get(user=self.buyer)

    def test_checkout_copies_the_name_in_all_languages(self):
        line = OrderItem.objects.get(order=self.order)

        self.assertEqual(
            (line.name_uz_lat, line.name_uz_cyr, line.name_ru, line.name_en),
            ('Ko‘ylak', 'Кўйлак', 'Рубашка', 'Shirt'),
        )

    def test_order_shows_the_name_in_the_chosen_language(self):
        response = self.client.get(f'/api/v1/orders/?lang=ru')

        self.assertEqual(response.json()[0]['lines'][0]['name'], 'Рубашка')

    def test_renaming_the_item_does_not_change_the_old_order(self):
        self.shirt.name_ru = 'Новая рубашка'
        self.shirt.save()

        response = self.client.get('/api/v1/orders/?lang=ru')

        self.assertEqual(response.json()[0]['lines'][0]['name'], 'Рубашка')

    def test_deleted_item_keeps_its_name_in_the_order(self):
        self.shirt.delete()

        response = self.client.get('/api/v1/orders/?lang=en')

        self.assertEqual(response.json()[0]['lines'][0]['name'], 'Shirt')

    def test_empty_language_falls_back_to_uz_lat(self):
        response = self.client.get('/api/v1/orders/?lang=uz-cyr')

        self.assertEqual(response.json()[0]['lines'][0]['name'], 'Кўйлак')
