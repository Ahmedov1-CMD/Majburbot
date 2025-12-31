from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message, InlineKeyboardButton, InlineKeyboardMarkup

from app.db import get_my_count, get_top_inviters

router = Router()

# =====================================
# GURUH TEKSHIRUVI
# =====================================

async def require_group(message: Message) -> bool:
    """Shaxsiy chatda yuborilsa xabar ko'rsatish"""
    if message.chat.type == "private":
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="GURUHGA QO'SHISH ✅", url="https://t.me/HisoblaydiProbot?startgroup=true")]
        ])
        
        await message.answer(
            "❗️ <b>Bu funksiya guruhda ishlaydi. Guruhga junating!</b>\n\n"
            "Qo'llanma bilan tanishib chiqing 👇",
            parse_mode="HTML",
            reply_markup=keyboard
        )
        return False
    return True

# =====================================
# /meni - MENING STATISTIKAM
# =====================================

@router.message(Command("meni", "my", "mymembers"))
async def meni_cmd(message: Message):
    """Foydalanuvchining statistikasi"""
    
    # ✅ Guruh tekshiruvi
    if not await require_group(message):
        return
    
    chat_id = message.chat.id
    user_id = message.from_user.id
    user = message.from_user

    count = await get_my_count(chat_id, user_id)
    
    # ✅ USERNAME
    if user.username:
        user_mention = f"@{user.username}"
    else:
        user_mention = f'<a href="tg://user?id={user_id}">{user.full_name}</a>'
    
    # ✅ VIDEO TUGMA
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📹 Video qo'llanma", url="https://t.me/FoydaliBotIar_tg/18")]
    ])
    
    # ✅ MATN
    if count == 0:
        text = f"{user_mention}\n❌ Siz hali odam qo'shmagansiz!"
    else:
        text = f"{user_mention}\n📊 Siz {count} ta odam qo'shgansiz!"
    
    await message.answer(text, parse_mode="HTML", reply_markup=keyboard)

# =====================================
# /sizni - BOSHQA ODAMNING STATISTIKASI
# =====================================

@router.message(Command("sizni", "yourmembers"))
async def sizni_cmd(message: Message):
    """Boshqa odamning statistikasini ko'rish"""
    
    # ✅ Guruh tekshiruvi
    if not await require_group(message):
        return
    
    # Reply tekshirish
    if not message.reply_to_message:
        await message.answer(
            "<b>Siz guruhga kim qancha odam qo'shganligini bilish uchun usha odamga (reply) qilib , /yourmembers so'zini junatishingiz kerak!</b>",
            parse_mode="HTML"
        )
        return
    
    chat_id = message.chat.id
    target_user_id = message.reply_to_message.from_user.id
    target_user = message.reply_to_message.from_user
    
    count = await get_my_count(chat_id, target_user_id)
    
    # Username
    if target_user.username:
        user_mention = f"@{target_user.username}"
    else:
        user_mention = f'<a href="tg://user?id={target_user_id}">{target_user.full_name}</a>'
    
    # VIDEO TUGMA
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📹 Video qo'llanma", url="https://t.me/FoydaliBotIar_tg/18")]
    ])
    
    # MATN
    if count == 0:
        text = f"📈 {user_mention}\n❌ Bu foydalanuvchi hali odam qo'shmagan!"
    else:
        text = f"📈 {user_mention}\n📊 Bu foydalanuvchi {count} ta odam qo'shgan!"
    
    await message.answer(text, parse_mode="HTML", reply_markup=keyboard)

# =====================================
# /top - TOP 10
# =====================================

@router.message(Command("top"))
async def top_cmd(message: Message):
    """TOP 10 eng faol a'zolar"""
    
    # ✅ Guruh tekshiruvi
    if not await require_group(message):
        return
    
    chat_id = message.chat.id
    
    top = await get_top_inviters(chat_id, limit=10)
    
    if not top:
        await message.answer("🏆 <b>TOP 10 - Eng faol a'zolar:</b>")
        return
    
    text = "🏆 <b>TOP 10 - Eng faol a'zolar:</b>\n\n"
    
    for i, (user_id, count) in enumerate(top, 1):
        # Foydalanuvchi ma'lumotlarini olish
        try:
            user = await message.bot.get_chat(user_id)
            
            # Username bilan mention
            if user.username:
                name = f"@{user.username}"
            else:
                name = f'<a href="tg://user?id={user_id}">{user.full_name}</a>'
        except:
            name = f"User {user_id}"
        
        # Medal
        if i == 1:
            emoji = "🥇"
        elif i == 2:
            emoji = "🥈"
        elif i == 3:
            emoji = "🥉"
        else:
            emoji = f"{i}."
        
        text += f"{emoji} {name} - {count} ta\n"
    
    await message.answer(text, parse_mode="HTML")




