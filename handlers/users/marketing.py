from aiogram import types
from aiogram.exceptions import TelegramBadRequest
from aiogram.filters import Command

from filters.admins_message import AdminMessageFilter
from loader import dp, bot
from utils.db_api.postgresql import db


@dp.message(Command('marketing'), AdminMessageFilter())
async def marketing(message: types.Message):
    users = await db.select_users()
    marketing_text = "Reklama texti!"
    for user in users:
        try:
            await bot.send_message(user['tg_id'], marketing_text)
        except TelegramBadRequest as e:
            await bot.send_message(message.chat.id, str(e))