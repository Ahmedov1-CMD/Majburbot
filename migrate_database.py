import aiosqlite
import asyncio

DATABASE = "bot.db"

async def migrate_database():
    print("🔄 Bazani yangilash boshlandi...")
    
    async with aiosqlite.connect(DATABASE) as db:
        # 1. Check if old channels table exists
        async with db.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name='channels'"
        ) as cursor:
            exists = await cursor.fetchone()
        
        if exists:
            print("📋 Eski 'channels' jadvali topildi")
            
            # 2. Rename old table to backup
            try:
                await db.execute("ALTER TABLE channels RENAME TO channels_old_backup")
                await db.commit()
                print("✅ Eski jadval zaxiralandi: channels_old_backup")
            except Exception as e:
                print(f"⚠️ Eski jadval zaxiralashda xato: {e}")
        
        # 3. Create new channels table with correct structure
        await db.execute("""
            CREATE TABLE IF NOT EXISTS channels (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                channel_id TEXT NOT NULL,
                url TEXT,
                name TEXT,
                members INTEGER DEFAULT 0,
                channel_group_link TEXT,
                type TEXT,
                status TEXT DEFAULT 'on',
                date DATETIME DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(channel_id)
            )
        """)
        await db.commit()
        print("✅ Yangi 'channels' jadvali yaratildi")
        
        # 4. Verify new table structure
        async with db.execute("PRAGMA table_info(channels)") as cursor:
            columns = await cursor.fetchall()
            print("\n📊 Yangi jadval strukturasi:")
            for col in columns:
                print(f"   - {col[1]} ({col[2]})")
        
        print("\n✅ Migratsiya muvaffaqiyatli yakunlandi!")
        print("ℹ️ Eski ma'lumotlar 'channels_old_backup' jadvalida saqlanmoqda")
        print("ℹ️ Agar kerak bo'lsa, bu jadvalni qo'lda o'chirishingiz mumkin")

if __name__ == "__main__":
    asyncio.run(migrate_database())