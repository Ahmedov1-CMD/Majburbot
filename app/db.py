import aiosqlite
from datetime import datetime, timedelta
from typing import Optional, List, Tuple

DATABASE = "bot.db"

# =====================================
# DATABASE INITIALIZATION
# =====================================

async def init_db():
    """Initialize database with all tables"""
    async with aiosqlite.connect(DATABASE) as db:
        # ===== ORIGINAL TABLES =====
        
        # Members count
        await db.execute("""
            CREATE TABLE IF NOT EXISTS members_count (
                chat_id INTEGER,
                user_id INTEGER,
                count INTEGER DEFAULT 0,
                PRIMARY KEY (chat_id, user_id)
            )
        """)
        
        # Group settings
        await db.execute("""
            CREATE TABLE IF NOT EXISTS group_settings (
                chat_id INTEGER PRIMARY KEY,
                required_invites INTEGER DEFAULT 0,
                is_active BOOLEAN DEFAULT 0,
                custom_text TEXT DEFAULT '',
                delete_time INTEGER DEFAULT 300
            )
        """)
        
        # ✅ CHANNELS TABLE (OLD - FOR ADMIN COMMANDS)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS channels (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER NOT NULL,
                channel_username TEXT NOT NULL,
                is_active INTEGER DEFAULT 1,
                UNIQUE(chat_id, channel_username)
            )
        """)
        
        # Exempted users
        await db.execute("""
            CREATE TABLE IF NOT EXISTS exempted_users (
                chat_id INTEGER,
                user_id INTEGER,
                PRIMARY KEY (chat_id, user_id)
            )
        """)
        
        # ===== NEW TABLES FOR STATISTICS =====
        
        # User tracking (for statistics)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS user_tracking (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                last_name TEXT,
                joined_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                last_active DATETIME DEFAULT CURRENT_TIMESTAMP,
                is_active BOOLEAN DEFAULT 1
            )
        """)
        
        # Group tracking (for statistics)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS group_tracking (
                chat_id INTEGER PRIMARY KEY,
                title TEXT,
                username TEXT,
                joined_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                last_active DATETIME DEFAULT CURRENT_TIMESTAMP,
                member_count INTEGER DEFAULT 0,
                is_active BOOLEAN DEFAULT 1
            )
        """)
        
        await db.commit()

# =====================================
# ORIGINAL FUNCTIONS (UNCHANGED)
# =====================================

async def add_member(chat_id: int, user_id: int, inc: int = 1):
    """Add member count"""
    async with aiosqlite.connect(DATABASE) as db:
        await db.execute("""
            INSERT INTO members_count (chat_id, user_id, count)
            VALUES (?, ?, ?)
            ON CONFLICT(chat_id, user_id) DO UPDATE SET count = count + ?
        """, (chat_id, user_id, inc, inc))
        await db.commit()

async def get_my_count(chat_id: int, user_id: int) -> int:
    """Get user's member count"""
    async with aiosqlite.connect(DATABASE) as db:
        async with db.execute(
            "SELECT count FROM members_count WHERE chat_id = ? AND user_id = ?",
            (chat_id, user_id)
        ) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else 0

async def reset_user_count(chat_id: int, user_id: int):
    """Reset user count to 0"""
    async with aiosqlite.connect(DATABASE) as db:
        await db.execute(
            "UPDATE members_count SET count = 0 WHERE chat_id = ? AND user_id = ?",
            (chat_id, user_id)
        )
        await db.commit()

async def delete_all_counts(chat_id: int):
    """Delete all counts for a chat"""
    async with aiosqlite.connect(DATABASE) as db:
        await db.execute("DELETE FROM members_count WHERE chat_id = ?", (chat_id,))
        await db.commit()

async def get_top_inviters(chat_id: int, limit: int = 10) -> List[Tuple[int, int]]:
    """Get top inviters"""
    async with aiosqlite.connect(DATABASE) as db:
        async with db.execute("""
            SELECT user_id, count FROM members_count 
            WHERE chat_id = ? AND count > 0
            ORDER BY count DESC LIMIT ?
        """, (chat_id, limit)) as cursor:
            return await cursor.fetchall()

async def add_bonus(chat_id: int, user_id: int, bonus: int):
    """Add bonus to user"""
    async with aiosqlite.connect(DATABASE) as db:
        await db.execute("""
            INSERT INTO members_count (chat_id, user_id, count)
            VALUES (?, ?, ?)
            ON CONFLICT(chat_id, user_id) DO UPDATE SET count = count + ?
        """, (chat_id, user_id, bonus, bonus))
        await db.commit()

async def transfer_balance(chat_id: int, from_user_id: int, to_user_id: int, amount: int):
    """Transfer balance between users"""
    async with aiosqlite.connect(DATABASE) as db:
        # Subtract from sender
        await db.execute(
            "UPDATE members_count SET count = count - ? WHERE chat_id = ? AND user_id = ?",
            (amount, chat_id, from_user_id)
        )
        
        # Add to receiver
        await db.execute("""
            INSERT INTO members_count (chat_id, user_id, count)
            VALUES (?, ?, ?)
            ON CONFLICT(chat_id, user_id) DO UPDATE SET count = count + ?
        """, (chat_id, to_user_id, amount, amount))
        
        await db.commit()

# =====================================
# GROUP SETTINGS (ORIGINAL)
# =====================================

async def set_required_invites(chat_id: int, count: int):
    """Set required invites count"""
    async with aiosqlite.connect(DATABASE) as db:
        is_active = 1 if count > 0 else 0
        await db.execute("""
            INSERT INTO group_settings (chat_id, required_invites, is_active)
            VALUES (?, ?, ?)
            ON CONFLICT(chat_id) DO UPDATE SET 
                required_invites = ?,
                is_active = ?
        """, (chat_id, count, is_active, count, is_active))
        await db.commit()

async def get_required_invites(chat_id: int) -> Tuple[int, bool]:
    """Get required invites count and status"""
    async with aiosqlite.connect(DATABASE) as db:
        async with db.execute(
            "SELECT required_invites, is_active FROM group_settings WHERE chat_id = ?",
            (chat_id,)
        ) as cursor:
            row = await cursor.fetchone()
            return (row[0], bool(row[1])) if row else (0, False)

async def set_custom_text(chat_id: int, text: str):
    """Set custom text for group"""
    async with aiosqlite.connect(DATABASE) as db:
        await db.execute("""
            INSERT INTO group_settings (chat_id, custom_text)
            VALUES (?, ?)
            ON CONFLICT(chat_id) DO UPDATE SET custom_text = ?
        """, (chat_id, text, text))
        await db.commit()

async def get_custom_text(chat_id: int) -> str:
    """Get custom text for group"""
    async with aiosqlite.connect(DATABASE) as db:
        async with db.execute(
            "SELECT custom_text FROM group_settings WHERE chat_id = ?",
            (chat_id,)
        ) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else ""

async def set_delete_time(chat_id: int, seconds: int):
    """Set message delete time"""
    async with aiosqlite.connect(DATABASE) as db:
        await db.execute("""
            INSERT INTO group_settings (chat_id, delete_time)
            VALUES (?, ?)
            ON CONFLICT(chat_id) DO UPDATE SET delete_time = ?
        """, (chat_id, seconds, seconds))
        await db.commit()

async def get_delete_time(chat_id: int) -> int:
    """Get message delete time"""
    async with aiosqlite.connect(DATABASE) as db:
        async with db.execute(
            "SELECT delete_time FROM group_settings WHERE chat_id = ?",
            (chat_id,)
        ) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else 300

# =====================================
# CHANNELS (FIXED - FOR ADMIN COMMANDS)
# =====================================

async def add_channel(chat_id: int, username: str):
    """Add channel to group"""
    async with aiosqlite.connect(DATABASE) as db:
        # Check if exists
        async with db.execute(
            "SELECT id FROM channels WHERE chat_id = ? AND channel_username = ?",
            (chat_id, username)
        ) as cursor:
            existing = await cursor.fetchone()
        
        if existing:
            return False
        
        # Insert
        await db.execute("""
            INSERT INTO channels (chat_id, channel_username, is_active)
            VALUES (?, ?, 1)
        """, (chat_id, username))
        await db.commit()
        return True

async def get_channels(chat_id: int):
    """Get channels for a group - Returns list of tuples (id, channel_username)"""
    async with aiosqlite.connect(DATABASE) as db:
        async with db.execute(
            "SELECT id, channel_username FROM channels WHERE chat_id = ? AND is_active = 1",
            (chat_id,)
        ) as cursor:
            return await cursor.fetchall()

async def remove_channel(channel_id: int):
    """Remove channel by database ID"""
    async with aiosqlite.connect(DATABASE) as db:
        await db.execute("DELETE FROM channels WHERE id = ?", (channel_id,))
        await db.commit()

async def has_active_channels(chat_id: int) -> bool:
    """Check if group has active channels"""
    channels = await get_channels(chat_id)
    return len(channels) > 0

# =====================================
# EXEMPTED USERS
# =====================================

async def add_exemption(chat_id: int, user_id: int):
    """Add exempted user"""
    async with aiosqlite.connect(DATABASE) as db:
        await db.execute("""
            INSERT OR IGNORE INTO exempted_users (chat_id, user_id)
            VALUES (?, ?)
        """, (chat_id, user_id))
        await db.commit()

async def remove_exemption(chat_id: int, user_id: int):
    """Remove exempted user"""
    async with aiosqlite.connect(DATABASE) as db:
        await db.execute(
            "DELETE FROM exempted_users WHERE chat_id = ? AND user_id = ?",
            (chat_id, user_id)
        )
        await db.commit()

async def is_exempted(chat_id: int, user_id: int) -> bool:
    """Check if user is exempted"""
    async with aiosqlite.connect(DATABASE) as db:
        async with db.execute(
            "SELECT 1 FROM exempted_users WHERE chat_id = ? AND user_id = ?",
            (chat_id, user_id)
        ) as cursor:
            return await cursor.fetchone() is not None

# =====================================
# STATISTICS TRACKING
# =====================================

async def update_user(user_id: int, username: str = None, first_name: str = None, last_name: str = None):
    """Update or add user to tracking"""
    async with aiosqlite.connect(DATABASE) as db:
        await db.execute("""
            INSERT INTO user_tracking (user_id, username, first_name, last_name, last_active)
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(user_id) DO UPDATE SET
                username = COALESCE(?, username),
                first_name = COALESCE(?, first_name),
                last_name = COALESCE(?, last_name),
                last_active = CURRENT_TIMESTAMP,
                is_active = 1
        """, (user_id, username, first_name, last_name, username, first_name, last_name))
        await db.commit()

async def mark_user_inactive(user_id: int):
    """Mark user as inactive (blocked bot)"""
    async with aiosqlite.connect(DATABASE) as db:
        await db.execute(
            "UPDATE user_tracking SET is_active = 0 WHERE user_id = ?",
            (user_id,)
        )
        await db.commit()

async def update_group(chat_id: int, title: str = None, username: str = None, member_count: int = 0):
    """Update or add group to tracking"""
    async with aiosqlite.connect(DATABASE) as db:
        await db.execute("""
            INSERT INTO group_tracking (chat_id, title, username, member_count, last_active)
            VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(chat_id) DO UPDATE SET
                title = COALESCE(?, title),
                username = COALESCE(?, username),
                member_count = ?,
                last_active = CURRENT_TIMESTAMP,
                is_active = 1
        """, (chat_id, title, username, member_count, title, username, member_count))
        await db.commit()

async def mark_group_inactive(chat_id: int):
    """Mark group as inactive (bot left)"""
    async with aiosqlite.connect(DATABASE) as db:
        await db.execute(
            "UPDATE group_tracking SET is_active = 0 WHERE chat_id = ?",
            (chat_id,)
        )
        await db.commit()

async def get_total_users() -> int:
    """Get total users count"""
    async with aiosqlite.connect(DATABASE) as db:
        async with db.execute("SELECT COUNT(*) FROM user_tracking") as cursor:
            row = await cursor.fetchone()
            return row[0] if row else 0

async def get_active_users() -> int:
    """Get active users count (active in last 30 days)"""
    async with aiosqlite.connect(DATABASE) as db:
        thirty_days_ago = (datetime.now() - timedelta(days=30)).isoformat()
        async with db.execute(
            "SELECT COUNT(*) FROM user_tracking WHERE last_active >= ? AND is_active = 1",
            (thirty_days_ago,)
        ) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else 0

async def get_users_joined_in_period(days: int) -> int:
    """Get users joined in last N days"""
    async with aiosqlite.connect(DATABASE) as db:
        period_start = (datetime.now() - timedelta(days=days)).isoformat()
        async with db.execute(
            "SELECT COUNT(*) FROM user_tracking WHERE joined_at >= ?",
            (period_start,)
        ) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else 0

async def get_total_groups() -> int:
    """Get total groups count"""
    async with aiosqlite.connect(DATABASE) as db:
        async with db.execute("SELECT COUNT(*) FROM group_tracking") as cursor:
            row = await cursor.fetchone()
            return row[0] if row else 0

async def get_active_groups() -> int:
    """Get active groups count"""
    async with aiosqlite.connect(DATABASE) as db:
        async with db.execute(
            "SELECT COUNT(*) FROM group_tracking WHERE is_active = 1"
        ) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else 0

async def get_groups_joined_in_period(days: int) -> int:
    """Get groups joined in last N days"""
    async with aiosqlite.connect(DATABASE) as db:
        period_start = (datetime.now() - timedelta(days=days)).isoformat()
        async with db.execute(
            "SELECT COUNT(*) FROM group_tracking WHERE joined_at >= ? AND is_active = 1",
            (period_start,)
        ) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else 0

async def get_inactive_users() -> int:
    """Get inactive users count (left or blocked)"""
    async with aiosqlite.connect(DATABASE) as db:
        async with db.execute(
            "SELECT COUNT(*) FROM user_tracking WHERE is_active = 0"
        ) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else 0

async def get_new_users_today() -> int:
    """Get new users joined today"""
    async with aiosqlite.connect(DATABASE) as db:
        today = datetime.now().date().isoformat()
        async with db.execute(
            "SELECT COUNT(*) FROM user_tracking WHERE DATE(joined_at) = ?",
            (today,)
        ) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else 0

async def get_new_groups_today() -> int:
    """Get new groups joined today"""
    async with aiosqlite.connect(DATABASE) as db:
        today = datetime.now().date().isoformat()
        async with db.execute(
            "SELECT COUNT(*) FROM group_tracking WHERE DATE(joined_at) = ? AND is_active = 1",
            (today,)
        ) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else 0

async def get_all_users():
    """Get all user IDs"""
    async with aiosqlite.connect(DATABASE) as db:
        async with db.execute("SELECT user_id FROM user_tracking WHERE is_active = 1") as cursor:
            return await cursor.fetchall()

async def get_all_groups():
    """Get all group IDs"""
    async with aiosqlite.connect(DATABASE) as db:
        async with db.execute("SELECT chat_id FROM group_tracking WHERE is_active = 1") as cursor:
            return await cursor.fetchall()