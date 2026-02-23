import asyncio
import logging
import os
from aiogram import Bot, Dispatcher
from dotenv import load_dotenv

from bot.handlers import user
from bot.middlewares.auth import AuthMiddleware
from database.db import engine
from database.models import Base

load_dotenv()

async def main():
    logging.basicConfig(level=logging.INFO)

    # Init DB (Create tables if not exist)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    bot_token = os.getenv("BOT_TOKEN")
    if not bot_token:
        logging.error("BOT_TOKEN not set")
        return

    bot = Bot(token=bot_token)
    dp = Dispatcher()

    # Register Middleware
    dp.message.middleware(AuthMiddleware())
    dp.callback_query.middleware(AuthMiddleware())

    # Register Routers
    dp.include_router(user.router)

    try:
        await dp.start_polling(bot)
    except Exception as e:
        logging.error(f"Error in polling: {e}")
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())
