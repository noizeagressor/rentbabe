from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo
from aiogram.utils.keyboard import InlineKeyboardBuilder
import os

WEBAPP_URL = os.getenv("WEBAPP_URL", "https://telegram.org/") # Placeholder

def get_deal_type_keyboard():
    builder = InlineKeyboardBuilder()
    builder.button(text="Снять", callback_data="deal_type:rent")
    builder.button(text="Купить", callback_data="deal_type:buy")
    builder.adjust(2)
    return builder.as_markup()

def get_city_keyboard(deal_type: str):
    builder = InlineKeyboardBuilder()
    # Using specific city strings to match DB/Listing
    # Listing mocks return "Санкт-Петербург", "Москва", "Другой город"
    # So callback data should reflect that or map to it.
    # I'll use the full string in callback data or map it.
    # Max callback data length is 64 bytes. UTF-8 "Санкт-Петербург" is long.
    # I'll use codes and map them in handler.
    builder.button(text="Санкт-Петербург", callback_data=f"city:{deal_type}:spb")
    builder.button(text="Москва", callback_data=f"city:{deal_type}:msk")
    builder.button(text="Другой город", callback_data=f"city:{deal_type}:other")
    builder.adjust(1)
    return builder.as_markup()

def get_settings_keyboard(deal_type: str, city_code: str):
    # Pass params to WebApp URL if needed, e.g. ?deal_type=rent&city=spb
    url = f"{WEBAPP_URL}?deal_type={deal_type}&city={city_code}"
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⚙️ Настройки поиска", web_app=WebAppInfo(url=url))]
    ])
    return markup
