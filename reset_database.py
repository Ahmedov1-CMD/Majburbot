import os
import asyncio
from app.db import init_db

async def reset_database():
    """Reset database - BARCHA MA'LUMOTLAR O'CHADI!"""
    
    # Database faylni o'chirish
    if os.path.exists("bot.db"):
        os.remove("bot.db")
        print("✅ Eski database o'chirildi")
    
    # Yangi database yaratish
    await init_db()
    print("✅ Yangi database yaratildi")
    print()
    print("⚠️ ESLATMA: Barcha eski ma'lumotlar o'chirildi!")
    print("   Endi bot ishga tushirganda tracking boshlanadi")

if __name__ == "__main__":
    asyncio.run(reset_database())