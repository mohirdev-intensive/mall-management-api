from rest_framework.test import APITestCase

from core import codes
from core.models import Cart, CartItem, Item, Order, OrderItem, User
from core.tests.test_catalog import make_category, make_floor, make_mall, make_shop

PASSWORD = 'Strong-pass-2026'


class CartAndOrderTests(APITestCase):
    """Cart and checkout: who may buy, one order per shop, price snapshots, privacy."""

    @classmethod
    def setUpTestData(cls):
        mall = make_mall()
        floor = make_floor(mall)
        floor.is_published = True  # shops on hidden floors cannot be bought from
        floor.save()
        category = make_category()
        cls.shop_a = make_shop(floor, category, name='Alpha')
        cls.shop_b = make_shop(floor, category, name='Beta')
        cls.shirt = Item.objects.create(shop=cls.shop_a, name_uz_lat='Ko‘ylak', name_ru='Рубашка', price=150000, sellable_quantity=5)
        cls.bread = Item.objects.create(shop=cls.shop_b, name_uz_lat='Non', name_ru='Хлеб', price=4000)
        cls.advice = Item.objects.create(shop=cls.shop_b, name_uz_lat='Maslahat', name_ru='Совет', price_type=Item.PriceType.ASK)
        cls.buyer = User.objects.create_user(
            username='+998901000001', phone='+998901000001', password=PASSWORD, phone_verified=True,
        )
        cls.unverified = User.objects.create_user(username='+998901000002', phone='+998901000002', password=PASSWORD)

    def setUp(self):
        self.client.force_authenticate(user=self.buyer)

    def add(self, item, quantity=1):
        return self.client.post('/api/v1/cart/items/', {'item': item.pk, 'quantity': quantity}, format='json')

    def test_unverified_customer_cannot_use_the_cart(self):
        self.client.force_authenticate(user=self.unverified)

        self.assertEqual(self.client.get('/api/v1/cart/').status_code, 403)
        self.assertEqual(self.add(self.shirt).status_code, 403)

    def test_verified_customer_adds_items_and_sees_totals_per_shop(self):
        self.add(self.shirt, 2)
        response = self.add(self.bread, 3)

        body = response.json()
        self.assertEqual(body['total'], 150000 * 2 + 4000 * 3)
        self.assertEqual(len(body['shops']), 2)

    def test_quantity_cannot_exceed_sellable_quantity(self):
        response = self.add(self.shirt, 6)

        self.assertEqual(response.status_code, 400)
        self.assertFalse(CartItem.objects.exists())

    def test_hidden_shop_items_cannot_be_added(self):
        self.shop_b.is_active = False
        self.shop_b.save()

        self.assertEqual(self.add(self.bread).status_code, 404)

    def test_checkout_makes_one_order_per_shop_and_empties_the_cart(self):
        self.add(self.shirt, 2)
        self.add(self.bread, 3)

        response = self.client.post('/api/v1/cart/checkout/', {'code': codes.create_code(self.client.handler._force_user, 'checkout')})

        self.assertEqual(response.status_code, 201)
        self.assertEqual(len(response.json()), 2)  # two shops, two orders
        self.assertEqual(Order.objects.filter(user=self.buyer).count(), 2)
        self.assertFalse(CartItem.objects.exists())

    def test_checkout_is_all_or_nothing(self):
        self.add(self.shirt, 2)
        self.add(self.bread, 1)
        # The shop closes after the item was put in the cart.
        self.shop_b.is_active = False
        self.shop_b.save()

        response = self.client.post('/api/v1/cart/checkout/', {'code': codes.create_code(self.client.handler._force_user, 'checkout')})

        self.assertEqual(response.status_code, 400)
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(CartItem.objects.count(), 2)  # nothing was removed from the cart

    def test_order_keeps_the_price_from_checkout_time(self):
        self.add(self.bread, 1)
        self.client.post('/api/v1/cart/checkout/', {'code': codes.create_code(self.client.handler._force_user, 'checkout')})
        self.bread.price = 9999
        self.bread.save()

        line = OrderItem.objects.get(name_uz_lat='Non')
        self.assertEqual(line.unit_price, 4000)

    def test_ask_the_shop_item_is_flagged_and_not_summed(self):
        self.add(self.advice, 1)
        self.client.post('/api/v1/cart/checkout/', {'code': codes.create_code(self.client.handler._force_user, 'checkout')})

        order = Order.objects.get(user=self.buyer)
        self.assertTrue(order.has_unpriced_items)
        self.assertEqual(order.total, 0)

    def test_customer_sees_only_own_orders(self):
        self.add(self.bread, 1)
        self.client.post('/api/v1/cart/checkout/', {'code': codes.create_code(self.client.handler._force_user, 'checkout')})
        other = User.objects.create_user(
            username='+998901000003', phone='+998901000003', password=PASSWORD, phone_verified=True,
        )
        self.client.force_authenticate(user=other)

        self.assertEqual(self.client.get('/api/v1/orders/').json(), [])
        own_order = Order.objects.get(user=self.buyer)
        self.assertEqual(self.client.get(f'/api/v1/orders/{own_order.pk}/').status_code, 404)

    def test_empty_checkout_is_rejected(self):
        self.assertEqual(self.client.post('/api/v1/cart/checkout/', {'code': codes.create_code(self.client.handler._force_user, 'checkout')}).status_code, 400)

    def test_quantity_zero_removes_the_line(self):
        self.add(self.bread, 2)

        response = self.client.patch(f'/api/v1/cart/items/{self.bread.pk}/', {'quantity': 0}, format='json')

        self.assertEqual(response.json()['total'], 0)
        self.assertFalse(Cart.objects.get(user=self.buyer).lines.exists())

    def test_bad_quantity_text_gives_400_not_500(self):
        self.add(self.bread, 1)

        response = self.client.patch(f'/api/v1/cart/items/{self.bread.pk}/', {'quantity': 'many'}, format='json')

        self.assertEqual(response.status_code, 400)


class TenantOrderTests(APITestCase):
    """A tenant sees and updates the status of orders for their own shop only."""

    @classmethod
    def setUpTestData(cls):
        floor = make_floor(make_mall())
        floor.is_published = True
        floor.save()
        category = make_category()
        cls.shop_a = make_shop(floor, category, name='Alpha')
        cls.shop_b = make_shop(floor, category, name='Beta')
        cls.item_a = Item.objects.create(shop=cls.shop_a, name_uz_lat='A item', name_ru='A', price=1000)
        cls.item_b = Item.objects.create(shop=cls.shop_b, name_uz_lat='B item', name_ru='B', price=2000)
        cls.tenant_a = User.objects.create_user(username='ta', password=PASSWORD, role=User.Role.TENANT)
        cls.shop_a.tenants.add(cls.tenant_a)
        cls.buyer = User.objects.create_user(username='+998901000009', phone='+998901000009', password=PASSWORD, phone_verified=True)
        cls.order_a = Order.objects.create(number='MA1', user=cls.buyer, shop=cls.shop_a, total=1000)
        cls.order_b = Order.objects.create(number='MB1', user=cls.buyer, shop=cls.shop_b, total=2000)

    def test_tenant_sees_only_own_shop_orders(self):
        self.client.force_login(self.tenant_a)

        response = self.client.get('/tenant/core/order/')

        self.assertContains(response, 'MA1')
        self.assertNotContains(response, 'MB1')

    def test_tenant_cannot_open_another_shops_order(self):
        self.client.force_login(self.tenant_a)

        response = self.client.get(f'/tenant/core/order/{self.order_b.pk}/change/', follow=True)

        self.assertNotContains(response, 'MB1')

    def test_tenant_cannot_create_or_delete_orders(self):
        self.client.force_login(self.tenant_a)

        self.assertEqual(self.client.get('/tenant/core/order/add/').status_code, 403)
        self.assertEqual(self.client.get(f'/tenant/core/order/{self.order_a.pk}/delete/').status_code, 403)
