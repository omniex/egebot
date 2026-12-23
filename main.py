import asyncio
import logging
import os
from aiogram import Bot, Dispatcher
from handlers import start, accentuation, admin
from database.db import init_db


async def main():
    BOT_TOKEN = os.getenv("BOT_TOKEN")
    logging.basicConfig(level=logging.DEBUG)

    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN not found in environment variables")

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()

    dp.include_router(start.router)
    dp.include_router(accentuation.router)
    dp.include_router(admin.router)

    init_db()

    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())