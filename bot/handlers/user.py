import json
import logging
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from bot.keyboards.main import get_deal_type_keyboard, get_city_keyboard, get_settings_keyboard
from database.db import async_session_maker
from database.models import SearchProfile

router = Router()

class SearchState(StatesGroup):
    deal_type = State()
    city = State()

@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Привет! Выбери тип сделки:", reply_markup=get_deal_type_keyboard())
    await state.set_state(SearchState.deal_type)

@router.callback_query(F.data.startswith("deal_type:"))
async def process_deal_type(callback: CallbackQuery, state: FSMContext):
    try:
        deal_type = callback.data.split(":")[1]
        await state.update_data(deal_type=deal_type)
        await callback.message.edit_text("Выбери город:", reply_markup=get_city_keyboard(deal_type))
        await state.set_state(SearchState.city)
    except Exception as e:
        logging.error(f"Error in deal_type handler: {e}")
        await callback.answer("Ошибка.")

@router.callback_query(F.data.startswith("city:"))
async def process_city(callback: CallbackQuery, state: FSMContext):
    try:
        parts = callback.data.split(":")
        deal_type = parts[1]
        city_code = parts[2]

        city_map = {
            "spb": "Санкт-Петербург",
            "msk": "Москва",
            "other": "Другой город"
        }
        city_name = city_map.get(city_code, "Другой город")

        await state.update_data(city=city_name)

        await callback.message.edit_text(
            f"Вы выбрали: {deal_type}, {city_name}.\nНажмите кнопку ниже, чтобы настроить параметры поиска.",
            reply_markup=get_settings_keyboard(deal_type, city_code)
        )
    except Exception as e:
        logging.error(f"Error in city handler: {e}")
        await callback.answer("Ошибка.")

@router.message(F.web_app_data)
async def process_web_app_data(message: Message, state: FSMContext):
    try:
        data = json.loads(message.web_app_data.data)
        logging.info(f"Received WebApp data: {data}")

        user_id = message.from_user.id

        async with async_session_maker() as session:
            new_profile = SearchProfile(
                user_id=user_id,
                deal_type=data.get('deal_type'),
                city=data.get('city'),
                filters={
                    "property_type": data.get("property_type"),
                    "rooms": data.get("rooms"),
                    "price_min": data.get("price_min"),
                    "price_max": data.get("price_max"),
                    "no_commission": data.get("no_commission")
                },
                is_active=True
            )
            session.add(new_profile)
            await session.commit()

        await message.answer(f"✅ Настройки сохранены!\nЯ буду присылать новые объявления по вашим параметрам.")
        await state.clear()

    except Exception as e:
        logging.error(f"Error processing WebApp data: {e}")
        await message.answer("Ошибка при обработке данных.")
