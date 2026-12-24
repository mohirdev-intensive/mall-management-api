"""The Telegram bot (aiogram). Run with: python manage.py runbot

It only links accounts and answers simple questions. Catalog and checkout stay on the website.
The bot token comes from the environment (TELEGRAM_BOT_TOKEN) and is never written in code.
"""

from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import CommandStart
from aiogram.types import KeyboardButton, Message, ReplyKeyboardMarkup
from asgiref.sync import sync_to_async
from django.db import close_old_connections

from .bot_lang import language_for
from .bot_texts import t
from .telegram import confirm_contact, receive_start_code

router = Router()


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

@router.message(CommandStart(deep_link=True))
async def start_with_code(message: Message, command) -> None:
    lang = await db_call(language_for)(message.from_user.id, message.from_user.language_code)
    ok = await db_call(receive_start_code)(command.args, message.from_user.id)
    if not ok:
        await message.answer(t('code_bad', lang))
        return
    keyboard = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=t('send_phone', lang), request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )
    await message.answer(t('code_ok', lang), reply_markup=keyboard)


@router.message(CommandStart())
async def start_plain(message: Message) -> None:
    lang = await db_call(language_for)(message.from_user.id, message.from_user.language_code)
    await message.answer(t('no_code', lang))


@router.message(F.contact)
async def got_contact(message: Message) -> None:
    contact = message.contact
    _, key, code = await db_call(confirm_contact)(message.from_user.id, contact.user_id, contact.phone_number)
    lang = await db_call(language_for)(message.from_user.id, message.from_user.language_code)
    await message.answer(t(key, lang, code=code))


async def run_bot(token: str) -> None:
    bot = Bot(token=token)
    dispatcher = Dispatcher()
    dispatcher.include_router(router)
    await dispatcher.start_polling(bot)
