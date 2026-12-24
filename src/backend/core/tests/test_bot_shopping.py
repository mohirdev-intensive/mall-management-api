from django.test import TestCase

from core import bot, bot_shopping
from core.bot_lang import set_language
from core.models import CartItem, Order, User

from .bot_data import buttons, make_item, make_shop

TG = 111


def customer(telegram_id, phone, verified=True):
    return User.objects.create(username=phone, phone=phone, telegram_id=telegram_id, phone_verified=verified)


class BotShoppingTests(TestCase):
    def setUp(self):
        self.user = customer(TG, '+998901111111')
        self.other = customer(222, '+998902222222')
        self.item = make_item(make_shop(1), 'Pen', price=5000, sellable_quantity=2)
        self.key = self.item.pk.hex

    def press(self, data, user_id=TG, lang='en'):
        return bot.build_screen(data, lang, user_id)

    def confirm_button(self):
        return buttons(self.press('co')[0])[0].data

    def test_add_stops_at_the_ready_quantity(self):
        self.assertEqual(self.press(f'add:{self.key}')[1], 'Added to the cart.')
        self.press(f'add:{self.key}')
        self.assertIn('only 2 ready', self.press(f'add:{self.key}')[1])
        self.assertEqual(CartItem.objects.get().quantity, 2)

    def test_minus_to_zero_removes_the_line(self):
        self.press(f'add:{self.key}')
        screen, _ = self.press(f'dec:{self.key}')
        self.assertIn('empty', screen.text)
        self.assertFalse(CartItem.objects.exists())

    def test_order_is_placed_once(self):
        self.press(f'add:{self.key}')
        confirm = self.confirm_button()
        self.assertIn('Order placed', self.press(confirm)[0].text)
        self.assertIn('Your orders', self.press(confirm)[0].text)  # double tap on the same button
        self.assertEqual(Order.objects.get().total, 5000)

    def test_a_cart_that_changed_after_the_confirm_screen_is_not_ordered(self):
        self.press(f'add:{self.key}')
        confirm = self.confirm_button()
        self.item.price = 9000
        self.item.save()
        self.assertIn('cart has changed', self.press(confirm)[0].text)
        self.assertFalse(Order.objects.exists())

    def test_not_linked_or_not_verified_cannot_shop(self):
        customer(333, '+998903333333', verified=False)
        for user_id in (333, 999):
            screen, _ = self.press(f'add:{self.key}', user_id)
            self.assertIn('Link your account', screen.text)
            self.assertIn('Link your account', self.press('cart', user_id)[0].text)
        self.assertFalse(CartItem.objects.exists())

    def test_another_person_cannot_open_my_order_or_change_my_cart(self):
        self.press(f'add:{self.key}')
        self.press(f'rm:{self.key}', user_id=222)
        self.assertEqual(CartItem.objects.count(), 1)
        self.press(self.confirm_button())
        order = Order.objects.get()
        self.assertIn('Not found', self.press(f'order:{order.pk.hex}', user_id=222)[0].text)
        self.assertIn('Pen en', self.press(f'order:{order.pk.hex}')[0].text)

    def test_status_message_uses_the_buyers_bot_language(self):
        set_language(TG, 'ru')
        self.press(f'add:{self.key}')
        self.press(self.confirm_button())
        order = Order.objects.get()
        order.status = Order.Status.READY
        order.save()
        message = order.notifications.get()
        self.assertEqual(message.title, f'Заказ {order.number}')
        self.assertIn('Статус: готов', message.body)

    def test_closed_shop_blocks_checkout(self):
        self.press(f'add:{self.key}')
        self.item.shop.is_active = False
        self.item.shop.save()
        screen = bot_shopping.cart(TG, 'en')
        self.assertIn('not taking orders', screen.text)
        self.assertNotIn('co', [b.data for b in buttons(screen)])
