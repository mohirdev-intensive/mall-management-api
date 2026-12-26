"""Real Telegram update objects through the real router; only the network call is replaced."""

from datetime import datetime, timezone
from unittest.mock import patch

from aiogram import Bot, Dispatcher
from aiogram.client.session.base import BaseSession
from aiogram.types import CallbackQuery, Chat, Contact, Message, Update, User
from asgiref.sync import async_to_sync
from django.test import TransactionTestCase, override_settings

from core import bot
from core.telegram import create_link_code
from core.models import Commentary, Notification, Shop, SupportMessage, User as Account

from .bot_data import make_shop


class RecordingSession(BaseSession):
    def __init__(self):
        super().__init__()
        self.calls = []

    async def make_request(self, bot, method, timeout=None):
        self.calls.append(method)

    async def stream_content(self, *args, **kwargs):
        yield b''

    async def close(self):
        pass


def message(text, chat_type='private', update_id=1):
    return Update(update_id=update_id, message=Message(
        message_id=update_id, date=datetime.now(timezone.utc), text=text,
        chat=Chat(id=7, type=chat_type), from_user=User(id=7, is_bot=False, first_name='A', language_code='en'),
    ))


def press(data):
    sent = message('old').message
    return Update(update_id=2, callback_query=CallbackQuery(
        id='1', chat_instance='1', data=data, message=sent, from_user=sent.from_user))


class DispatchTests(TransactionTestCase):
    def setUp(self):
        make_shop(1)
        self.session = RecordingSession()
        self.bot = Bot(token='1:test', session=self.session)
        self.dispatcher = Dispatcher()
        self.dispatcher.include_router(bot.build_router())

    def feed(self, update):
        self.session.calls.clear()
        async_to_sync(self.dispatcher.feed_update)(self.bot, update)
        return self.session.calls

    def texts(self, update):
        return [getattr(call, 'text', None) for call in self.feed(update)]

    def test_start_menu_search_and_language(self):
        self.assertIn('Choose a language:', self.texts(message('/start')))
        self.assertIn('Catalog. Choose a section:', self.texts(message('🛍 Catalog')))
        self.assertIn('Results for “Shop1”:', self.texts(message('Shop1'))[0])
        self.assertIn('Язык сохранён.', self.texts(press('lang:ru')))
        self.assertIn('Каталог. Выберите раздел:', self.texts(press('cats:0')))

    def reply(self, text, to):
        update = message(text, update_id=3)
        me = User(id=self.bot.id, is_bot=True, first_name='Bot')
        original = message(to).message.model_copy(update={'from_user': me})
        return Update(update_id=3, message=update.message.model_copy(update={'reply_to_message': original}))

    def test_replies_reach_the_admin_and_the_shopper(self):
        Account.objects.create(username='admin', telegram_id=8, role=Account.Role.ADMIN)
        Account.objects.create(username='b', phone='+998900000007', telegram_id=7, phone_verified=True)
        with patch('core.tasks.deliver_notification.apply_async'):
            prompt = self.feed(message('✉️ Contact the admin'))[0].text
            self.assertIn('Your message was sent to the admin.', self.texts(self.reply('Parking?', to=prompt)))
            Account.objects.filter(telegram_id=7).update(telegram_id=None, phone_verified=False)
            Account.objects.filter(telegram_id=8).update(telegram_id=7)  # the same test chat is now the admin
            ref = SupportMessage.objects.get().ref
            self.assertIn('The answer was sent.', self.texts(self.reply('Yes.', to=f'✉️ #{ref}\nParking?')))

    @override_settings(TELEGRAM_CHANNEL_ID='@mall_channel')
    def test_news_command_and_its_button(self):
        Account.objects.create(username='admin', telegram_id=7, role=Account.Role.ADMIN)
        self.assertIn('Big news', self.texts(message('/news Big news')))
        preview = message('Big news').message
        update = Update(update_id=4, callback_query=CallbackQuery(
            id='2', chat_instance='1', data='ny', message=preview, from_user=preview.from_user))
        with patch('core.tasks.deliver_notification.apply_async'):
            self.assertIn('Big news\n\n✅ Sent to the channel.', self.texts(update))
        self.assertEqual(Notification.objects.get().body, 'Big news')

    def test_staff_start_link_answers_with_a_code_and_asks_no_phone(self):
        tenant = Account.objects.create(username='ten', role=Account.Role.TENANT)
        answer = self.texts(message(f'/start {create_link_code(tenant).code}'))
        self.assertIn('Your confirmation code:', answer[0])
        self.assertEqual(len(answer), 1)

    def test_complaint_button_asks_for_a_reason_and_saves_the_reply(self):
        tenant = Account.objects.create(username='ten', telegram_id=7, role=Account.Role.TENANT)
        shop = Shop.objects.get()
        shop.tenants.add(tenant)
        comment = Commentary.objects.create(author=Account.objects.create(username='c'), shop=shop, text='Bad')
        prompt = self.feed(press(f'cm:{comment.pk.hex}'))[-1].text
        self.assertTrue(prompt.startswith(f'⚠️ #{comment.pk.hex}\n'))
        self.assertIn('Complaint sent.', self.texts(self.reply('Not true', to=prompt))[0])
        comment.refresh_from_db()
        self.assertEqual(comment.complaint, 'Not true')

    def test_start_reset_then_contact_sends_the_code(self):
        Account.objects.create(username='+998901112233', phone='+998901112233')
        self.assertIn('send your own phone number', self.texts(message('/start reset'))[0])
        shared = message('x', update_id=5)
        shared = Update(update_id=5, message=shared.message.model_copy(update={
            'text': None, 'contact': Contact(phone_number='998901112233', first_name='A', user_id=7)}))
        self.assertIn('Password reset code:', self.texts(shared)[0])

    def share_contact_after(self, start):
        Account.objects.get_or_create(username='+998901112233', phone='+998901112233')
        self.feed(message(start))
        sent = message('x', update_id=5).message.model_copy(update={
            'text': None, 'contact': Contact(phone_number='998901112233', first_name='A', user_id=7)})
        return self.feed(Update(update_id=5, message=sent))

    @override_settings(FRONTEND_URL='https://mall.example')
    def test_code_is_followed_by_a_button_to_the_site(self):
        button = self.share_contact_after('/start reset')[-1].reply_markup.inline_keyboard[0][0]
        self.assertEqual(button.url, 'https://mall.example/reset?step=code&lang=en')

    @override_settings(FRONTEND_URL='http://localhost:5173')
    def test_no_button_for_a_local_site(self):
        self.assertEqual(len(self.share_contact_after('/start reset')), 1)  # Telegram refuses such links

    @override_settings(FRONTEND_URL='https://mall.example')
    def test_verifying_the_phone_leads_to_the_verify_page(self):
        user = Account.objects.create(username='+998901112233', phone='+998901112233')
        calls = self.share_contact_after(f'/start {create_link_code(user).code}')
        self.assertEqual(calls[-1].reply_markup.inline_keyboard[0][0].url, 'https://mall.example/verify?step=code&lang=en')

    def test_group_chats_get_no_answer(self):
        self.assertEqual(self.feed(message('🛒 Cart', chat_type='group')), [])
