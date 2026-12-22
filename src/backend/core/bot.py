"""The Telegram bot (aiogram). Run with: python manage.py runbot

It only links accounts and answers simple questions. Catalog and checkout stay on the website.
The bot token comes from the environment (TELEGRAM_BOT_TOKEN) and is never written in code.
"""

from aiogram import Bot, Dispatcher, F, Router
from aiogram.filters import CommandStart
from aiogram.types import KeyboardButton, Message, ReplyKeyboardMarkup
from asgiref.sync import sync_to_async

from .telegram import confirm_contact, receive_start_code

router = Router()

MESSAGES = {
    'no_code': "Saytdagi «Telegram bilan bog‘lash» tugmasini bosing, shunda sizga maxsus havola beriladi.",
    'code_ok': "Tasdiqlash uchun pastdagi tugma orqali telefon raqamingizni yuboring.",
    'code_bad': "Havola yaroqsiz yoki muddati o‘tgan. Saytdan qaytadan oling.",
    'linked': "Rahmat! Telefoningiz tasdiqlandi. Endi xarid qilishingiz mumkin.",
    'contact_not_yours': "Iltimos, faqat o‘zingizning kontaktingizni yuboring.",
    'no_pending_link': "Avval saytdan havola oling.",
    'phone_mismatch': "Bu raqam saytdagi hisobingiz raqamiga mos kelmadi.",
    'telegram_already_used': "Bu Telegram akkaunt boshqa hisobga bog‘langan.",
}


@router.message(CommandStart(deep_link=True))
async def start_with_code(message: Message, command) -> None:
    ok = await sync_to_async(receive_start_code)(command.args, message.from_user.id)
    if not ok:
        await message.answer(MESSAGES['code_bad'])
        return
    keyboard = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text='📱 Telefonni yuborish', request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )
    await message.answer(MESSAGES['code_ok'], reply_markup=keyboard)


@router.message(CommandStart())
async def start_plain(message: Message) -> None:
    await message.answer(MESSAGES['no_code'])


@router.message(F.contact)
async def got_contact(message: Message) -> None:
    contact = message.contact
    ok, key = await sync_to_async(confirm_contact)(message.from_user.id, contact.user_id, contact.phone_number)
    await message.answer(MESSAGES[key])


async def run_bot(token: str) -> None:
    bot = Bot(token=token)
    dispatcher = Dispatcher()
    dispatcher.include_router(router)
    await dispatcher.start_polling(bot)
