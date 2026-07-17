import asyncio
import logging
import sys

from loader import dp, bot
import middlewares, filters, handlers
from utils.db_api.postgresql import db
# from middlewares.check_subscribe import SubscribeMessageMiddleware
from utils.notify_admins import on_startup_notify
from utils.set_bot_commands import set_default_commands


async def on_startup():
    await db.create_pool()
    # await db.drop_table_users()
    # await db.create_table_users()

    # Birlamchi komandalar (/star va /help)
    await set_default_commands()

    # Bot ishga tushgani haqida adminga xabar berish
    await on_startup_notify()


async def main() -> None:
    dp.startup.register(on_startup)
    await dp.start_polling(bot)

# Middleware ro'yxatdan o'tkazish
# dp.message.middleware(SubscribeMessageMiddleware())       # messagelar uchun
# dp.callback_query.middleware(SubscribeMessageMiddleware())


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    asyncio.run(main())
