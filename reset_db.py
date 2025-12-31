"""
DATABASE RESET SKRIPT
Bu skript bot.db ni to'liq tozalaydi va qayta yaratadi
"""

import asyncio
import aiosqlite
import os

DB_NAME = "bot.db"

async def reset_database():
    """Database ni tozalash va qayta yaratish"""
    
    print("🔄 Database reset boshlanmoqda...")
    
    # 1. Eski database ni o'chirish
    if os.path.exists(DB_NAME):
        os.remove(DB_NAME)
        print("🗑️ Eski bot.db o'chirildi")
    
    # 2. Yangi database yaratish
    async with aiosqlite.connect(DB_NAME) as db:
        
        # A'zolar soni
        await db.execute("""
        CREATE TABLE members_count (
            chat_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            count INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (chat_id, user_id)
        )
        """)
        print("✅ members_count jadvali yaratildi")
        
        # Guruh sozlamalari
        await db.execute("""
        CREATE TABLE group_settings (
            chat_id INTEGER PRIMARY KEY,
            required_invites INTEGER DEFAULT 0,
            is_active INTEGER DEFAULT 0
        )
        """)
        print("✅ group_settings jadvali yaratildi")
        
        await db.commit()
    
    print("🎉 Database muvaffaqiyatli yaratildi!")
    print()
    print("📊 Jadvallar:")
    print("  1. members_count - A'zolar hisobi")
    print("  2. group_settings - Guruh sozlamalari")
    print()
    print("✅ Botni qayta ishga tushiring: python main.py")

if __name__ == "__main__":
    asyncio.run(reset_database())