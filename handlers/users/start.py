from aiogram import types
from aiogram.filters import CommandStart

from data import config
from loader import dp
from utils.db_api.postgresql import db


@dp.message(CommandStart())
async def bot_start(message: types.Message):
    # Foydalanuvchini bazaga qo‘shamiz
    try:
        user_data = await db.add_user(
            tg_id=str(message.from_user.id),
            tg_fullname=message.from_user.full_name,
            fullname=message.from_user.full_name,
            tg_username=message.from_user.username,
            phone_number=None
        )
        await message.answer(f"Salom, {message.from_user.full_name}! Siz bazaga qo‘shildingiz ✅\n"
                             f"Ma'lumotlaringiz: {user_data}")
    except Exception as e:
        await message.answer(str(e))

    if str(message.from_user.id) in config.ADMINS:
        # Adminga xabar beramiz
        count = await db.count_users()
        resp_text = f"Hozirda bazada {count} ta foydalanuvchi bor!"
        await message.reply(resp_text)