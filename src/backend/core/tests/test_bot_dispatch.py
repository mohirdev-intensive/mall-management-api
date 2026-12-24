"""Real Telegram update objects through the real router; only the network call is replaced."""

from datetime import datetime, timezone

from aiogram import Bot, Dispatcher
from aiogram.client.session.base import BaseSession
from aiogram.types import CallbackQuery, Chat, Message, Update, User
from asgiref.sync import async_to_sync
from django.test import TransactionTestCase

from core import bot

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

    def test_group_chats_get_no_answer(self):
        self.assertEqual(self.feed(message('🛒 Cart', chat_type='group')), [])
