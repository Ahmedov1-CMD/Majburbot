import asyncio
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from app.config import BOT_TOKEN
from app.db import init_db

# ✅ BARCHA HANDLERLAR
from app.handlers.start_help import router as start_help_router
from app.handlers.members import router as members_router
from app.handlers.stats import router as stats_router
from app.handlers.admin_commands import router as admin_router
from app.handlers.callbacks import router as callbacks_router
from app.handlers.owner_panel import router as owner_router

async def main():
    # Bazani boshlash
    await init_db()

    bot = Bot(BOT_TOKEN)
    
    # ✅ FSM STORAGE
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    # ✅ ROUTERLAR TO'G'RI TARTIB BILAN
    # MUHIM: start_help members dan OLDIN bo'lishi kerak!
    dp.include_router(owner_router)        # 0️⃣ Owner panel
    dp.include_router(start_help_router)   # 1️⃣ Start/Help (BIRINCHI!)
    dp.include_router(callbacks_router)    # 2️⃣ Callback handlerlar
    dp.include_router(admin_router)        # 3️⃣ Admin buyruqlar
    dp.include_router(stats_router)        # 4️⃣ Statistika buyruqlar
    dp.include_router(members_router)      # 5️⃣ Members (OXIRGI!)

    print("✅ Routerlar ulandi:")
    print("   0. Owner Panel")
    print("   1. Start/Help (Commands)")
    print("   2. Callbacks")
    print("   3. Admin")
    print("   4. Stats")
    print("   5. Members (Text messages)")
    print()
    print("🤖 Bot ishga tushdi...")
    print("📊 Owner: /panel")
    print("   User:  /start /help /meni /sizni /top")
    print("   Admin: /add /set /unlink /textforce /deforce /priv")
    
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())



