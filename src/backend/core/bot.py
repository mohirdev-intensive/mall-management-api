"""The Telegram bot (aiogram). Run with: python manage.py runbot

Handlers only: screens are built in bot_catalog.py and bot_shopping.py, account rules live in telegram.py.
The bot answers in private chats only, so nobody's data appears in a group.
The bot token comes from the environment (TELEGRAM_BOT_TOKEN) and is never written in code.
"""

import asyncio
import re
import time
from collections import defaultdict, deque
from uuid import UUID

from aiogram import BaseMiddleware, Bot, Dispatcher, F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command, CommandStart
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application
from aiohttp import web
from aiogram.types import (
    CallbackQuery,
    ForceReply,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    Message,
    ReplyKeyboardMarkup,
)
from asgiref.sync import sync_to_async
from django.conf import settings
from django.db import close_old_connections

from . import bot_catalog as catalog
from . import bot_shopping as shopping
from . import bot_staff as staff
from .bot_lang import language_for, set_language, toggle_order_updates
from .bot_screen import Button, Screen, site_row
from .bot_texts import LANGUAGE_NAMES, LANGUAGES, TEXTS, t
from .telegram import (
    RESET_START,
    confirm_contact,
    receive_start_code,
    reset_contact,
    staff_link_code,
    start_reset,
)

MENU_KEYS = ('menu_catalog', 'menu_search', 'menu_cart', 'menu_orders', 'menu_contact', 'menu_language')
# The text of a menu button in any language -> the menu key. The keyboard may be older than the language choice.
MENU_LABELS = {label: key for key in MENU_KEYS for label in TEXTS[key]}


def db_call(func):
    """Run database code from the async bot.

    The bot runs for days and Django closes broken connections only between web requests,
    so without this every message would fail after a database restart.
    """

    def run(*args):
        close_old_connections()
        try:
            return func(*args)
        finally:
            close_old_connections()

    return sync_to_async(run)


class Throttle(BaseMiddleware):
    """At most LIMIT updates per SECONDS from one person (in memory: one bot process)."""

    LIMIT, SECONDS = 20, 10

    def __init__(self):
        self.seen = defaultdict(deque)

    def allows(self, user_id, now=None):
        now = time.monotonic() if now is None else now
        times = self.seen[user_id]
        while times and times[0] <= now - self.SECONDS:
            times.popleft()
        if len(times) >= self.LIMIT:
            return False
        times.append(now)
        return True

    async def __call__(self, handler, event, data):
        if self.allows(event.from_user.id):
            return await handler(event, data)
        if isinstance(event, CallbackQuery):
            lang = await db_call(language_for)(event.from_user.id, event.from_user.language_code)
            await event.answer(t('too_fast', lang))
        return None  # extra messages are dropped silently


async def lang_of(event):
    return await db_call(language_for)(event.from_user.id, event.from_user.language_code)


def menu_keyboard(lang):
    label = {key: KeyboardButton(text=t(key, lang)) for key in MENU_KEYS}
    return ReplyKeyboardMarkup(
        keyboard=[
            [label['menu_catalog'], label['menu_search']],
            [label['menu_cart'], label['menu_orders']],
            [label['menu_contact'], label['menu_language']],
        ],
        resize_keyboard=True,
    )


def inline(screen):
    if not screen.rows:
        return None
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text=b.label, url=b.url) if b.url
            else InlineKeyboardButton(text=b.label, callback_data=b.data)
            for b in row
        ]
        for row in screen.rows
    ])


async def send(message, screen):
    await message.answer(screen.text, reply_markup=inline(screen))


async def show(callback, screen, notice=None):
    """Replace the message under the pressed button with the next screen."""
    await callback.answer(notice)
    try:
        await callback.message.edit_text(screen.text, reply_markup=inline(screen))
    except TelegramBadRequest as error:
        if 'message is not modified' not in str(error):  # the same button pressed twice
            raise


def language_screen(lang):
    return Screen(t('choose_language', lang), [[Button(LANGUAGE_NAMES[code], f'lang:{code}')] for code in LANGUAGES])


def contact_keyboard(lang):
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=t('send_phone', lang), request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


async def start_with_code(message: Message, command) -> None:
    lang = await lang_of(message)
    if command.args == RESET_START:
        await db_call(start_reset)(message.from_user.id, lang)
        await message.answer(t('reset_ask', lang), reply_markup=contact_keyboard(lang))
        return
    staff_answer = await db_call(staff_link_code)(command.args, message.from_user.id)
    if staff_answer is not None:
        key, code = staff_answer
        await message.answer(t(key, lang, code=code), reply_markup=menu_keyboard(lang))
        return
    ok = await db_call(receive_start_code)(command.args, message.from_user.id)
    if not ok:
        await message.answer(t('code_bad', lang), reply_markup=menu_keyboard(lang))
        return
    await message.answer(t('code_ok', lang), reply_markup=contact_keyboard(lang))


async def start_plain(message: Message) -> None:
    lang = await lang_of(message)
    await message.answer(f"{t('welcome', lang)}\n\n{t('no_code', lang)}", reply_markup=menu_keyboard(lang))
    await send(message, language_screen(lang))


# Where the person types the code they have just received.
CODE_PAGES = {'code_sent': '/verify?step=code', 'reset_code': '/reset?step=code'}


async def got_contact(message: Message) -> None:
    contact = message.contact
    lang = await lang_of(message)
    reset = await db_call(reset_contact)(message.from_user.id, contact.user_id, contact.phone_number)
    if reset is None:
        _, key, code = await db_call(confirm_contact)(message.from_user.id, contact.user_id, contact.phone_number)
    else:
        key, code = reset
    url = f'{settings.FRONTEND_URL}/reset?step=code'
    # A reset that can be retried keeps the "send my number" button.
    retry = reset is not None and key in ('reset_wait', 'contact_not_yours')
    keyboard = contact_keyboard(lang) if retry else menu_keyboard(lang)
    await message.answer(t(key, lang, code=code, url=url), reply_markup=keyboard)
    # A second message: one message cannot carry both the menu keyboard and a link button.
    rows = site_row(CODE_PAGES[key], lang) if key in CODE_PAGES else []
    if rows:
        await send(message, Screen(t('continue_on_site', lang), rows))


async def choose_language(message: Message) -> None:
    await send(message, language_screen(await lang_of(message)))


async def search_command(message: Message, command) -> None:
    lang = await lang_of(message)
    await send(message, await db_call(catalog.search)(lang, command.args or ''))


async def menu(message: Message) -> None:
    lang = await lang_of(message)
    key = MENU_LABELS[message.text]
    if key == 'menu_catalog':
        screen = await db_call(catalog.categories)(lang)
    elif key == 'menu_cart':
        screen = await db_call(shopping.cart)(message.from_user.id, lang)
    elif key == 'menu_orders':
        screen = await db_call(shopping.orders)(message.from_user.id, lang)
    elif key == 'menu_contact':
        if await db_call(shopping.buyer_for)(message.from_user.id) is None:
            screen = shopping.need_link(lang)
        else:
            await message.answer(t('contact_prompt', lang), reply_markup=ForceReply())
            return
    elif key == 'menu_search':
        screen = Screen(t('search_prompt', lang))
    else:
        screen = language_screen(lang)
    await send(message, screen)


# The first line of a forwarded shopper message (notifications title).
SUPPORT_REF = re.compile(r'^✉️ #([0-9a-f]{10})\n')


# The first line of the question "why do you complain?".
COMPLAINT_REF = re.compile(r'^⚠️ #([0-9a-f]{32})\n')


def complaint_reply(message: Message, bot: Bot):
    original = message.reply_to_message
    if original is None or original.from_user is None or original.from_user.id != bot.id or not original.text:
        return False
    match = COMPLAINT_REF.match(original.text)
    return {'commentary_id': match.group(1)} if match else False


async def complain_pressed(callback: CallbackQuery) -> None:
    lang = await lang_of(callback)
    commentary_id = callback.data.partition(':')[2]
    try:
        found = await db_call(staff.tenant_commentary)(callback.from_user.id, UUID(commentary_id))
    except ValueError:
        found = None
    if found is None:
        await callback.answer(t('not_found', lang))
        return
    await callback.answer()
    await callback.message.answer(f"⚠️ #{found.pk.hex}\n{t('complaint_prompt', lang)}", reply_markup=ForceReply())


async def complaint_written(message: Message, commentary_id) -> None:
    lang = await lang_of(message)
    answer = await db_call(staff.complain)(message.from_user.id, UUID(commentary_id), message.text, lang)
    await message.answer(answer, reply_markup=menu_keyboard(lang))


def reply_to_bot(message: Message, bot: Bot):
    """Filter: a reply to our contact prompt, or an admin's reply to a forwarded message."""
    original = message.reply_to_message
    if original is None or original.from_user is None or original.from_user.id != bot.id or not original.text:
        return False
    if original.text in TEXTS['contact_prompt']:
        return {'support_ref': None}
    match = SUPPORT_REF.match(original.text)
    return {'support_ref': match.group(1)} if match else False


async def replied(message: Message, support_ref) -> None:
    lang = await lang_of(message)
    if support_ref is None:
        answer = await db_call(staff.message_to_admins)(message.from_user.id, message.text, lang)
    else:
        answer = await db_call(staff.answer_shopper)(message.from_user.id, support_ref, message.text, lang)
    await message.answer(answer, reply_markup=menu_keyboard(lang))


async def my_id(message: Message) -> None:
    """For tenants and admins: the number a mall admin puts into their account."""
    await message.answer(t('your_id', await lang_of(message), id=message.from_user.id))


async def promotions_waiting(message: Message) -> None:
    lang = await lang_of(message)
    for screen in await db_call(staff.pending_promotions)(message.from_user.id, lang):
        await send(message, screen)


async def news(message: Message, command) -> None:
    lang = await lang_of(message)
    await send(message, await db_call(staff.news_preview)(message.from_user.id, command.args, lang))


async def report(message: Message) -> None:
    lang = await lang_of(message)
    await send(message, await db_call(staff.today_report)(message.from_user.id, lang))


async def news_button(callback: CallbackQuery) -> None:
    lang = await lang_of(callback)
    if callback.data == 'nn':
        await show(callback, Screen(t('news_dropped', lang)))
        return
    # The posted text is the text of the preview message itself (without a time limit on old messages).
    text = getattr(callback.message, 'text', None)
    screen, notice = await db_call(staff.publish_news)(callback.from_user.id, text, lang)
    if screen is None:
        await callback.answer(notice, show_alert=True)
        return
    await show(callback, screen, notice)


async def free_text(message: Message) -> None:
    """Any other text is a search."""
    lang = await lang_of(message)
    await send(message, await db_call(catalog.search)(lang, message.text))


async def language_chosen(callback: CallbackQuery) -> None:
    code = callback.data.partition(':')[2]
    if not await db_call(set_language)(callback.from_user.id, code):
        await callback.answer()
        return
    await callback.answer()
    # A new message, because only a new message can replace the menu keyboard.
    await callback.message.answer(t('language_saved', code), reply_markup=menu_keyboard(code))


# callback data is '<name>' or '<name>:<id>' or '<name>:<id>:<page>'
CATALOG_SCREENS = {
    'cats': lambda lang, args: catalog.categories(lang, int(args[0])),
    'floors': lambda lang, args: catalog.floors(lang),
    'cat': lambda lang, args: catalog.category_shops(lang, UUID(args[0]), int(args[1])),
    'flr': lambda lang, args: catalog.floor_shops(lang, UUID(args[0]), int(args[1])),
    'shop': lambda lang, args: catalog.shop_card(lang, UUID(args[0])),
    'items': lambda lang, args: catalog.shop_items(lang, UUID(args[0]), int(args[1])),
    'item': lambda lang, args: catalog.item_card(lang, UUID(args[0])),
}


# Personal screens: they also get the Telegram id of the person who pressed.
SHOPPING_SCREENS = {
    'cart': lambda user_id, lang, args: shopping.cart(user_id, lang),
    'co': lambda user_id, lang, args: shopping.confirm(user_id, lang),
    'ok': lambda user_id, lang, args: shopping.place_order(user_id, args[0], lang),
    'orders': lambda user_id, lang, args: shopping.orders(user_id, lang, int(args[0])),
    'order': lambda user_id, lang, args: shopping.order_card(user_id, lang, UUID(args[0])),
}
CART_STEPS = {'inc': 1, 'dec': -1, 'rm': 0}


def build_screen(data, lang, user_id=None):
    """(screen, notice) for a button press. screen is None when the message should stay as it is.

    Unknown or broken data (old or forged buttons) gives the 'not found' notice.
    """
    name, *args = data.split(':')
    try:
        if name in CATALOG_SCREENS:
            return CATALOG_SCREENS[name](lang, args), None
        if name in SHOPPING_SCREENS:
            return SHOPPING_SCREENS[name](user_id, lang, args), None
        if name == 'add':
            notice = shopping.add_one(user_id, UUID(args[0]), lang)
            return (None, notice) if notice else (shopping.need_link(lang), None)
        if name in ('oa', 'ocy'):
            return staff.set_order_status(user_id, UUID(args[0]), 'accepted' if name == 'oa' else 'cancelled', lang)
        if name == 'oc':
            return staff.ask_cancel(user_id, UUID(args[0]), lang)
        if name == 'ob':
            return staff.show_order(user_id, UUID(args[0]), lang)
        if name == 'mute':
            on = toggle_order_updates(user_id, lang)
            return shopping.orders(user_id, lang), t('updates_on' if on else 'updates_off', lang)
        if name in ('pa', 'pr'):
            return staff.decide(user_id, UUID(args[0]), args[1], name == 'pa', lang)
        if name in CART_STEPS:
            notice = shopping.change(user_id, UUID(args[0]), CART_STEPS[name], lang)
            return shopping.cart(user_id, lang), notice
    except (ValueError, IndexError):
        pass
    return None, t('not_found', lang)


async def pressed(callback: CallbackQuery) -> None:
    lang = await lang_of(callback)
    screen, notice = await db_call(build_screen)(callback.data, lang, callback.from_user.id)
    if screen is None:
        await callback.answer(notice)
        return
    await show(callback, screen, notice)


def build_router():
    router = Router()
    router.message.filter(F.chat.type == 'private')
    router.callback_query.filter(F.message.chat.type == 'private')
    throttle = Throttle()
    router.message.middleware(throttle)
    router.callback_query.middleware(throttle)

    router.message.register(start_with_code, CommandStart(deep_link=True))
    router.message.register(start_plain, CommandStart())
    router.message.register(got_contact, F.contact)
    router.message.register(choose_language, Command('language'))
    router.message.register(search_command, Command('search'))
    router.message.register(my_id, Command('id'))
    router.message.register(promotions_waiting, Command('promos'))
    router.message.register(news, Command('news'))
    router.message.register(report, Command('report'))
    router.message.register(menu, F.text.in_(MENU_LABELS))
    router.message.register(complaint_written, F.text, ~F.text.startswith('/'), complaint_reply)
    router.message.register(replied, F.text, ~F.text.startswith('/'), reply_to_bot)
    router.message.register(free_text, F.text, ~F.text.startswith('/'))
    router.callback_query.register(language_chosen, F.data.startswith('lang:'))
    router.callback_query.register(news_button, F.data.in_({'ny', 'nn'}))
    router.callback_query.register(complain_pressed, F.data.startswith('cm:'))
    router.callback_query.register(pressed, F.data)
    return router


WEBHOOK_PATH = '/telegram/webhook'


def new_dispatcher():
    dispatcher = Dispatcher()
    dispatcher.include_router(build_router())
    return dispatcher


async def run_polling(token: str) -> None:
    """Local: the bot asks Telegram for updates."""
    bot = Bot(token=token)
    await bot.delete_webhook()  # Telegram gives no updates to polling while a webhook is set
    await new_dispatcher().start_polling(bot)


def webhook_app(dispatcher, bot, secret):
    """Telegram sends the secret in a header; requests without it get 401."""
    app = web.Application()
    SimpleRequestHandler(dispatcher=dispatcher, bot=bot, secret_token=secret).register(app, path=WEBHOOK_PATH)
    setup_application(app, dispatcher, bot=bot)
    return app


async def run_webhook(token: str, public_url: str, secret: str, port: int) -> None:
    """Server: Telegram calls us. The reverse proxy does HTTPS and forwards to this port."""
    bot = Bot(token=token)
    runner = web.AppRunner(webhook_app(new_dispatcher(), bot, secret))
    await runner.setup()
    await web.TCPSite(runner, '0.0.0.0', port).start()
    await bot.set_webhook(public_url.rstrip('/') + WEBHOOK_PATH, secret_token=secret)
    try:
        await asyncio.Event().wait()  # until the process is stopped
    finally:
        await runner.cleanup()
