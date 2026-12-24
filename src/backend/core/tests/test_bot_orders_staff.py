from core import bot
from core.bot_lang import toggle_order_updates
from core.models import CartItem, Notification, Order, User
from core.orders import checkout, get_cart

from .bot_data import make_item, make_shop
from .test_bot_staff import ADMIN, BUYER, TENANT, StaffTestCase, person


class TenantOrderTests(StaffTestCase):
    def setUp(self):
        super().setUp()
        CartItem.objects.create(cart=get_cart(self.buyer), item=make_item(self.shop))
        self.order = checkout(self.buyer)[0]
        self.key = self.order.pk.hex

    def press(self, data, user_id=TENANT):
        return bot.build_screen(data, 'en', user_id)

    def status(self):
        return Order.objects.get(pk=self.order.pk).status

    def test_accept_then_cancel_with_a_second_press(self):
        request = Notification.objects.get(user=self.tenant)
        self.assertEqual([b['callback_data'][:3] for b in request.buttons[0]], ['oa:', 'oc:'])

        self.press(f'oa:{self.key}')
        self.assertEqual(self.status(), 'accepted')
        self.assertIn('accepted', self.press(f'oa:{self.key}')[0].text)
        self.assertIn('cannot be undone', self.press(f'oc:{self.key}')[0].text)
        self.assertEqual(self.status(), 'accepted')
        self.press(f'ocy:{self.key}')
        self.assertEqual(self.status(), 'cancelled')
        self.assertIn('already changed', self.press(f'oa:{self.key}')[1])
        self.assertEqual(Notification.objects.filter(user=self.buyer).count(), 2)

    def test_nobody_but_the_shops_tenant_can_change_it(self):
        stranger = person(9, User.Role.TENANT)
        make_shop(2).tenants.add(stranger)
        for user_id in (9, BUYER, ADMIN):
            for action in ('oa', 'oc', 'ocy', 'ob'):
                self.assertIsNone(self.press(f'{action}:{self.key}', user_id)[0])
        self.assertEqual(self.status(), 'new')

    def test_muted_buyer_gets_no_status_message(self):
        self.assertFalse(toggle_order_updates(BUYER, 'en'))
        self.press(f'oa:{self.key}')
        self.assertFalse(Notification.objects.filter(user=self.buyer).exists())
        screen, notice = self.press('mute', BUYER)
        self.assertIn('on', notice)
        self.assertIn('mute', [b.data for row in screen.rows for b in row])
