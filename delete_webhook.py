import asyncio
import os
from aiogram import Bot
from dotenv import load_dotenv

load_dotenv()

async def main():
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise ValueError("BOT_TOKEN topilmadi. .env faylni tekshir.")
    bot = Bot(token)
    await bot.delete_webhook(drop_pending_updates=True)
    print("✅ Webhook o‘chirildi")

if __name__ == "__main__":
    asyncio.run(main())
