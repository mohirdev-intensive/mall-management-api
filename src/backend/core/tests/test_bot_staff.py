from datetime import timedelta
from unittest.mock import patch

from aiogram import Bot, Dispatcher
from aiohttp.test_utils import TestClient, TestServer
from asgiref.sync import async_to_sync
from django.core.management.base import CommandError
from django.test import SimpleTestCase, TestCase, override_settings
from django.utils import timezone

from core import bot, bot_staff, notifications
from core.management.commands.runbot import webhook_settings
from core.models import CartItem, Notification, Promotion, SupportMessage, User
from core.orders import checkout, get_cart

from .bot_data import make_item, make_shop, names

ADMIN, TENANT, BUYER = 1, 2, 3


def person(telegram_id, role, **extra):
    return User.objects.create(username=f'u{telegram_id}', telegram_id=telegram_id, role=role, **extra)


class StaffTestCase(TestCase):
    def setUp(self):
        self.admin = person(ADMIN, User.Role.ADMIN)
        self.tenant = person(TENANT, User.Role.TENANT)
        self.buyer = person(BUYER, User.Role.CUSTOMER, phone='+998901234567', phone_verified=True)
        self.shop = make_shop(1)
        self.shop.tenants.add(self.tenant)

    def promotion(self, **extra):
        now = timezone.now()
        return Promotion.objects.create(**{
            'shop': self.shop, **names('title', 'Sale'), 'discount_percent': 20,
            'starts_at': now, 'ends_at': now + timedelta(days=3), **extra,
        })

    def rows(self, user):
        return list(Notification.objects.filter(user=user))


class NewOrderTests(StaffTestCase):
    def test_only_the_shops_own_tenant_is_told(self):
        stranger = person(9, User.Role.TENANT)
        make_shop(2).tenants.add(stranger)
        CartItem.objects.create(cart=get_cart(self.buyer), item=make_item(self.shop), quantity=2)

        order = checkout(self.buyer)[0]

        message = Notification.objects.get()
        self.assertEqual((message.user, message.order), (self.tenant, order))
        self.assertIn(order.number, message.title)
        self.assertIn('10 000', message.body)
        self.assertIn('+998901234567', message.body)


@override_settings(TELEGRAM_CHANNEL_ID='@mall_channel')
class PromotionApprovalTests(StaffTestCase):
    def press(self, user_id, action='pa', promotion=None):
        promotion = promotion or self.promo
        data = f'{action}:{promotion.pk.hex}:{notifications.promotion_fingerprint(promotion)}'
        return bot.build_screen(data, 'en', user_id)

    def setUp(self):
        super().setUp()
        self.promo = self.promotion()

    def status(self):
        return Promotion.objects.get(pk=self.promo.pk).channel_status

    def test_publishing_asks_the_shops_tenant_once_with_buttons(self):
        self.promo.save()
        request = Notification.objects.get()
        self.assertEqual((request.user, self.status()), (self.tenant, 'pending'))
        self.assertEqual([b['callback_data'][:3] for b in request.buttons[0]], ['pa:', 'pr:'])

    def test_draft_asks_only_when_it_is_published(self):
        Notification.objects.all().delete()
        draft = self.promotion(status=Promotion.Status.DRAFT)
        self.assertFalse(Notification.objects.exists())
        draft.status = Promotion.Status.PUBLISHED
        draft.save()
        self.assertEqual(Notification.objects.count(), 1)

    def test_approve_posts_once_and_tells_the_tenant_after_sending(self):
        self.press(TENANT)
        self.assertIn('already decided', self.press(TENANT)[1])
        post = Notification.objects.get(chat_id='@mall_channel')
        self.assertIn('Sale uz_lat (-20%)', post.body)
        self.assertIn('Sale ru', post.body)
        self.assertEqual(self.status(), 'approved')

        with patch('core.notifications.send_message') as send:
            notifications.deliver(post.pk)

        self.assertEqual(send.call_args.args[0], '@mall_channel')
        self.assertEqual(self.status(), 'posted')
        self.assertEqual(len(self.rows(self.tenant)), 2)  # the question and the result

    def test_reject_posts_nothing(self):
        self.press(TENANT, 'pr')
        self.assertEqual(self.status(), 'rejected')
        self.assertFalse(Notification.objects.filter(chat_id='@mall_channel').exists())
        self.assertEqual(len(self.rows(self.tenant)), 1)

    def test_only_the_shops_tenant_can_decide(self):
        stranger = person(9, User.Role.TENANT)
        make_shop(2).tenants.add(stranger)
        for user_id in (ADMIN, BUYER, 9, 999):
            self.press(user_id)
        self.assertEqual(self.status(), 'pending')
        self.assertEqual(len(bot_staff.pending_promotions(TENANT, 'en')), 1)
        self.assertIn('No promotions', bot_staff.pending_promotions(9, 'en')[0].text)
        self.assertIn('Not found', bot_staff.pending_promotions(ADMIN, 'en')[0].text)

    def test_changed_text_must_be_looked_at_again(self):
        old = f'pa:{self.promo.pk.hex}:{notifications.promotion_fingerprint(self.promo)}'
        self.promo.discount_percent = 90
        self.promo.save()
        self.assertIn('has changed', bot.build_screen(old, 'en', TENANT)[1])
        self.assertEqual(self.status(), 'pending')

    def test_without_a_channel_it_stays_waiting(self):
        with override_settings(TELEGRAM_CHANNEL_ID=''):
            self.assertIn('not set up', self.press(TENANT)[1])
        self.assertEqual(self.status(), 'pending')


class ContactTests(StaffTestCase):
    def test_question_goes_to_the_admin_and_the_answer_comes_back(self):
        bot_staff.message_to_admins(BUYER, 'Where is parking?', 'en')
        question = Notification.objects.get(user=self.admin)
        ref = bot.SUPPORT_REF.match(f'{question.title}\n{question.body}').group(1)

        bot_staff.answer_shopper(ADMIN, ref, 'Behind the mall.', 'en')

        self.assertEqual(Notification.objects.get(user=self.buyer).body, 'Behind the mall.')
        self.assertEqual(SupportMessage.objects.count(), 2)

    def test_only_an_admin_can_answer(self):
        bot_staff.message_to_admins(BUYER, 'Hi', 'en')
        ref = SupportMessage.objects.get().ref
        bot_staff.answer_shopper(TENANT, ref, 'fake', 'en')
        self.assertEqual(SupportMessage.objects.count(), 1)

    def test_limit_and_unlinked(self):
        for _ in range(bot_staff.CONTACT_LIMIT):
            bot_staff.message_to_admins(BUYER, 'Hi', 'en')
        self.assertIn('Too many', bot_staff.message_to_admins(BUYER, 'Hi', 'en'))
        self.assertIn('Link your account', bot_staff.message_to_admins(999, 'Hi', 'en'))
        self.assertEqual(SupportMessage.objects.count(), bot_staff.CONTACT_LIMIT)


class WebhookTests(SimpleTestCase):
    def test_request_without_the_secret_is_refused(self):
        async def statuses():
            app = bot.webhook_app(Dispatcher(), Bot(token='1:test'), 's' * 32)
            async with TestClient(TestServer(app)) as client:
                update = {'update_id': 1}
                without = await client.post(bot.WEBHOOK_PATH, json=update)
                right = await client.post(bot.WEBHOOK_PATH, json=update,
                                          headers={'X-Telegram-Bot-Api-Secret-Token': 's' * 32})
                return without.status, right.status

        self.assertEqual(async_to_sync(statuses)(), (401, 200))

    def test_unsafe_settings_are_refused(self):
        good = {'TELEGRAM_WEBHOOK_URL': 'https://x.example', 'TELEGRAM_WEBHOOK_SECRET': 'a' * 32}
        self.assertEqual(webhook_settings(good)[2], 8080)
        for broken in ({'TELEGRAM_WEBHOOK_URL': 'http://x.example'}, {'TELEGRAM_WEBHOOK_SECRET': 'short'}):
            with self.assertRaises(CommandError):
                webhook_settings({**good, **broken})
