from aiogram import BaseMiddleware
from aiogram.types import Message, TelegramObject
from typing import Callable, Dict, Any, Awaitable

from app.db import update_user, update_group

class TrackingMiddleware(BaseMiddleware):
    """Automatic user and group tracking middleware"""
    
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        # Track user if message exists
        if isinstance(event, Message):
            user = event.from_user
            chat = event.chat
            
            # Track user
            if user:
                await update_user(
                    user_id=user.id,
                    username=user.username,
                    first_name=user.first_name,
                    last_name=user.last_name
                )
            
            # Track group if it's a group chat
            if chat and chat.type in ("group", "supergroup"):
                # Get member count
                try:
                    member_count = await event.bot.get_chat_member_count(chat.id)
                except:
                    member_count = 0
                
                await update_group(
                    chat_id=chat.id,
                    title=chat.title,
                    username=chat.username,
                    member_count=member_count
                )
        
        # Continue processing
        return await handler(event, data)