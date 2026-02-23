from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import Message, CallbackQuery
from sqlalchemy import select
from database.models import User
from database.db import async_session_maker

class AuthMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: Dict[str, Any]
    ) -> Any:

        user = getattr(event, "from_user", None)

        if user:
            async with async_session_maker() as session:
                stmt = select(User).where(User.id == user.id)
                result = await session.execute(stmt)
                db_user = result.scalar_one_or_none()

                if not db_user:
                    new_user = User(id=user.id, username=user.username)
                    session.add(new_user)
                    await session.commit()

        return await handler(event, data)
