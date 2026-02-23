import asyncio
import os
import logging
from celery import Celery
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from aiogram import Bot
from dotenv import load_dotenv

from database.db import async_session_maker
from database.models import Listing, SearchProfile
from parser.clients.mock_client import MockClient

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
celery_app = Celery('parser_worker', broker=REDIS_URL, backend=REDIS_URL)

monitor_interval = float(os.getenv("MONITOR_INTERVAL", 60.0))

celery_app.conf.beat_schedule = {
    'monitor-every-60s': {
        'task': 'parser.tasks.monitor_listings',
        'schedule': monitor_interval,
    },
}

def match_filters(filters: dict, listing_data: dict) -> bool:
    """
    Checks if listing matches the profile filters.
    filters keys: price_min, price_max, rooms, no_commission
    listing_data keys: price, rooms, commission
    """
    try:
        # Price Min
        if filters.get('price_min'):
            if listing_data['price'] < int(filters['price_min']):
                return False

        # Price Max
        if filters.get('price_max'):
            if listing_data['price'] > int(filters['price_max']):
                return False

        # Rooms (list of strings)
        if filters.get('rooms'):
            # If listing rooms is "1" and filter rooms is ["1", "2"] -> match
            # Ensure types match. Listing rooms is str. Filter rooms should be list of str.
            if str(listing_data['rooms']) not in filters['rooms']:
                return False

        # No Commission
        if filters.get('no_commission'):
            # If user wants no commission (True), and listing has commission (>0) -> mismatch
            if listing_data.get('commission', 0) > 0:
                return False

        return True
    except Exception as e:
        logger.error(f"Error matching filters: {e}")
        return False

async def send_notification(bot: Bot, user_id: int, listing: Listing):
    text = (
        f"🏠 <b>Новое объявление!</b>\n"
        f"Город: {listing.city}\n"
        f"Цена: {listing.price} руб.\n"
        f"Комнат: {listing.rooms}\n"
        f"Адрес: {listing.address}\n"
        f"<a href='{listing.url}'>Ссылка</a>"
    )
    try:
        # Use URLInputFile if it's a URL, but for simple strings send_photo handles it usually.
        # But aiogram 3 often prefers InputFile types.
        # Passing string url to photo=... works in many cases if Telegram server can fetch it.
        # However, for robustness:
        await bot.send_photo(chat_id=user_id, photo=listing.photo_url, caption=text, parse_mode='HTML')
        logger.info(f"Sent notification to {user_id} for listing {listing.id}")
    except Exception as e:
        logger.error(f"Failed to send to {user_id}: {e}")

async def process_listings():
    client = MockClient()
    try:
        listings_data = await client.get_listings()
    except Exception as e:
        logger.error(f"Error fetching listings: {e}")
        return

    bot_token = os.getenv("BOT_TOKEN")
    if not bot_token:
        logger.error("BOT_TOKEN not set")
        return

    bot = Bot(token=bot_token)

    async with async_session_maker() as session:
        for data in listings_data:
            # Check uniqueness
            stmt = select(Listing).where(Listing.hash_signature == data['hash_signature'])
            result = await session.execute(stmt)
            existing = result.scalar_one_or_none()

            if existing:
                continue

            # Extract deal_type for matching (not in Listing model)
            deal_type = data.get('deal_type')

            # Prepare data for DB
            # Filter keys that exist in Listing columns
            model_keys = Listing.__table__.columns.keys()
            db_data = {k: v for k, v in data.items() if k in model_keys}

            new_listing = Listing(**db_data)
            session.add(new_listing)
            try:
                await session.commit()
            except Exception as e:
                logger.error(f"Error saving listing: {e}")
                await session.rollback()
                continue

            # Find matching profiles
            if not deal_type:
                continue

            query = select(SearchProfile).where(
                SearchProfile.city == new_listing.city,
                SearchProfile.deal_type == deal_type,
                SearchProfile.is_active == True
            )
            result = await session.execute(query)
            profiles = result.scalars().all()

            for profile in profiles:
                # profile.filters is a dict from JSON column
                if match_filters(profile.filters, data):
                    await send_notification(bot, profile.user_id, new_listing)

    await bot.session.close()

@celery_app.task(name='parser.tasks.monitor_listings')
def monitor_listings():
    asyncio.run(process_listings())
