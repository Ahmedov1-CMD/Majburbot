from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, InlineKeyboardButton, InlineKeyboardMarkup, CallbackQuery, ChatPermissions
import asyncio
import re

from app.db import (
    add_bonus, reset_user_count, delete_all_counts, transfer_balance,
    set_required_invites, get_required_invites,
    add_channel, get_channels, remove_channel, has_active_channels,
    add_exemption, remove_exemption,
    set_custom_text, get_custom_text,
    set_delete_time, get_delete_time,
    get_my_count
)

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
# ADMIN TEKSHIRISH
# =====================================

async def is_admin(message: Message) -> bool:
    try:
        chat_id = message.chat.id
        user_id = message.from_user.id
        member = await message.bot.get_chat_member(chat_id, user_id)
        return member.status in ["creator", "administrator"]
    except:
        return False

async def get_user_id_from_message(message: Message):
    """ID yoki reply dan user_id olish"""
    # Reply tekshirish
    if message.reply_to_message:
        return message.reply_to_message.from_user.id, message.reply_to_message.from_user
    
    # ID tekshirish (matnda)
    text = message.text.strip()
    parts = text.split()
    
    if len(parts) >= 2:
        try:
            user_id = int(parts[1])
            # User ma'lumotlarini olishga urinish
            try:
                user = await message.bot.get_chat_member(message.chat.id, user_id)
                return user_id, user.user
            except:
                return user_id, None
        except ValueError:
            pass
    
    return None, None

# =====================================
# /add - MAJBURIY ODAM QO'SHISH
# =====================================

@router.message(Command("add"))
async def add_cmd(message: Message):
    """Majburiy odam qo'shish tizimini sozlash"""
    
    # ✅ Guruh tekshiruvi
    if not await require_group(message):
        return
    
    # ✅ Admin tekshiruvi (mention bilan)
    if not await is_admin(message):
        user = message.from_user
        user_mention = f'<a href="tg://user?id={user.id}">{user.full_name}</a>'
        await message.answer(
            f"{user_mention} <b>Ushbu buyruq faqat adminlar uchun ishlaydi!</b>",
            parse_mode="HTML"
        )
        return
    
    chat_id = message.chat.id
    text = message.text.strip()
    parts = text.split()
    
    # /add off - O'chirish
    if len(parts) == 2 and parts[1].lower() == "off":
        await set_required_invites(chat_id, 0)
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📹 Video qo'llanma", url="https://t.me/c/2038493028/4")]
        ])
        
        sent = await message.answer(
            "👥 <b>ODAM QO'SHISH TOXTADI ❌</b>\n\n"
            "✅ <b>Barcha cheklovlar olib tashlandi!</b>",
            parse_mode="HTML",
            reply_markup=keyboard
        )
        
        await asyncio.sleep(10)
        try:
            await sent.delete()
        except:
            pass
        return
    
    # /add 10 - Son bilan
    if len(parts) == 2:
        try:
            count = int(parts[1])
            
            # Kanal tekshiruvi
            if count > 0 and await has_active_channels(chat_id):
                channels = await get_channels(chat_id)
                channel_list = ", ".join([f"@{ch[1]}" for ch in channels])
                
                await message.answer(
                    f"⚠️ <b>Kanallar ulangan!</b>\n\n"
                    f"Ulangan kanallar: {channel_list}\n\n"
                    f"Avval kanallarni o'chiring: /unlink",
                    parse_mode="HTML"
                )
                return
            
            await set_required_invites(chat_id, count)
            
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="📹 Video qo'llanma", url="https://t.me/c/2038493028/4")]
            ])
            
            sent = await message.answer(
                f"👥 <b>ODAM QO'SHISH YOQILDI ✅</b>\n\n"
                f"TARIF: {count} ta!",
                parse_mode="HTML",
                reply_markup=keyboard
            )
            
            await asyncio.sleep(10)
            try:
                await sent.delete()
            except:
                pass
            return
        
        except ValueError:
            pass
    
    # /add - Tugmalar bilan
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="0 🗑", callback_data=f"req:0"),
            InlineKeyboardButton(text="5", callback_data=f"req:5"),
            InlineKeyboardButton(text="10", callback_data=f"req:10"),
            InlineKeyboardButton(text="15", callback_data=f"req:15"),
            InlineKeyboardButton(text="20", callback_data=f"req:20")
        ],
        [
            InlineKeyboardButton(text="40", callback_data=f"req:40"),
            InlineKeyboardButton(text="60", callback_data=f"req:60"),
            InlineKeyboardButton(text="80", callback_data=f"req:80"),
            InlineKeyboardButton(text="100", callback_data=f"req:100"),
            InlineKeyboardButton(text="❌", callback_data=f"req:cancel")
        ],
    ])
    
    await message.answer(
        "👥 <b>Guruhda majburiy odam qo'shishni qancha qilib belgilay? 👇</b>",
        parse_mode="HTML",
        reply_markup=keyboard
    )

# =====================================
# /set - KANAL ULASH
# =====================================

@router.message(Command("set"))
async def set_cmd(message: Message):
    """Kanal ulash"""
    
    # ✅ Guruh tekshiruvi
    if not await require_group(message):
        return
    
    # ✅ Admin tekshiruvi (mention bilan)
    if not await is_admin(message):
        user = message.from_user
        user_mention = f'<a href="tg://user?id={user.id}">{user.full_name}</a>'
        await message.answer(
            f"{user_mention} <b>Ushbu buyruq faqat adminlar uchun ishlaydi!</b>",
            parse_mode="HTML"
        )
        return
    
    text = message.text.strip()
    parts = text.split()
    
    # ✅ Xato: Kanal username yo'q (REPLY TO ADMIN)
    if len(parts) < 2:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="GURUHGA QO'SHISH ✅", url="https://t.me/HisoblaydiProbot?startgroup=true")]
        ])
        
        await message.reply(
            "🚫 <b>Kanal username kiriting!</b>\n\n"
            "🔰 <b>Namuna:</b> <code>/set @FoydaliBotIar_tg</code>",
            parse_mode="HTML",
            reply_markup=keyboard
        )
        return
    
    username = parts[1].replace("@", "")
    chat_id = message.chat.id
    
    # Bot kanalda admin ekanligini tekshirish
    try:
        bot_member = await message.bot.get_chat_member(f"@{username}", (await message.bot.me()).id)
        
        if bot_member.status not in ["creator", "administrator"]:
            await message.answer(
                f"🚫 <b>Kanalga meni admin qilmagansiz yoki noto'g'ri urindingiz.</b>\n\n"
                f"📣 Botni @{username} kanaliga admin qiling!",
                parse_mode="HTML"
            )
            return
    except Exception as e:
        # ✅ REPLY TO ADMIN + TUGMA
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="GURUHGA QO'SHISH ✅", url="https://t.me/HisoblaydiProbot?startgroup=true")]
        ])
        
        await message.reply(
            f"🚫 <b>Kanalga meni admin qilmagansiz yoki noto'g'ri urindingiz.</b>\n\n",
            parse_mode="HTML",
            reply_markup=keyboard
        )
        return
    
    # Kanalni qo'shish
    success = await add_channel(chat_id, username)
    
    # ✅ XATO: Kanal allaqachon ro'yxatda (REPLY + TUGMA)
    if not success:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="GURUHGA QO'SHISH ✅", url="https://t.me/HisoblaydiProbot?startgroup=true")]
        ])
        
        await message.reply(
            f"⚠️ <b>Ushbu @{username} kanal avvaldan mavjud!</b>",
            parse_mode="HTML",
            reply_markup=keyboard
        )
        return
    
    # Agar odam qo'shish yoqilgan bo'lsa, avtomatik o'chirish
    required, is_active = await get_required_invites(chat_id)
    if is_active and required > 0:
        await set_required_invites(chat_id, 0)
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="GURUHGA QO'SHISH ✅", url="https://t.me/HisoblaydiProbot?startgroup=true")]
        ])
        
        await message.answer(
            f"✅ <b> @{username} Kanal sozlandi. Endi guruh a'zolari kanallarga a'zo bo'lmaguncha guruhda yoza olishmaydi.</b>\n\n"
            f"⚠️ <b>Majburiy odam qo'shish avtomatik o'chirildi!</b>",
            parse_mode="HTML",
            reply_markup=keyboard
        )
    else:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="GURUHGA QO'SHISH ✅", url="https://t.me/HisoblaydiProbot?startgroup=true")]
        ])
        
        await message.answer(
            f"✅ <b> @{username} Kanal sozlandi. Endi guruh a'zolari kanallarga a'zo bo'lmaguncha guruhda yoza olishmaydi.</b>",
            parse_mode="HTML",
            reply_markup=keyboard
        )

# =====================================
# /unlink - KANALLAR RO'YXATI
# =====================================

@router.message(Command("unlink"))
async def unlink_cmd(message: Message):
    """Kanallar ro'yxati - kanal nomlari bilan"""
    
    # ✅ Guruh tekshiruvi
    if not await require_group(message):
        return
    
    # ✅ Admin tekshiruvi (mention bilan)
    if not await is_admin(message):
        user = message.from_user
        user_mention = f'<a href="tg://user?id={user.id}">{user.full_name}</a>'
        await message.answer(
            f" {user_mention} <b>Ushbu buyruq faqat adminlar uchun ishlaydi!</b>",
            parse_mode="HTML"
        )
        return
    
    chat_id = message.chat.id
    channels = await get_channels(chat_id)
    
    if not channels:
        await message.answer("Ulangan kanallar yo'q.")
        return
    
    # ✅ KANAL NOMLARINI OLISH
    keyboard_rows = []
    for channel_id, username in channels:
        try:
            # Kanal ma'lumotlarini olish
            channel_info = await message.bot.get_chat(f"@{username}")
            channel_title = channel_info.title  # ← Kanal nomi
        except:
            # Agar olib bo'lmasa, username ishlatamiz
            channel_title = f"@{username}"
        
        keyboard_rows.append([
            InlineKeyboardButton(text=f" {channel_title} ", url=f"https://t.me/{username}"),
            InlineKeyboardButton(text="🗑", callback_data=f"unlink_channel:{channel_id}")
        ])
    
    keyboard_rows.append([
        InlineKeyboardButton(text="❌", callback_data="close_unlink")
    ])
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_rows)
    
    await message.answer(
        f"<b>Qaysi kanalni o'chirmoqchisiz?</b>",
        parse_mode="HTML",
        reply_markup=keyboard
    )

# =====================================
# /textforce - CUSTOM MATN
# =====================================

@router.message(Command("textforce"))
async def textforce_cmd(message: Message):
    """Majburiy odam qo'shish matnini sozlash"""
    
    # ✅ Guruh tekshiruvi
    if not await require_group(message):
        return
    
    # ✅ Admin tekshiruvi (mention bilan)
    if not await is_admin(message):
        user = message.from_user
        user_mention = f'<a href="tg://user?id={user.id}">{user.full_name}</a>'
        await message.answer(
            f" {user_mention} <b>Ushbu buyruq faqat adminlar uchun ishlaydi!</b>",
            parse_mode="HTML"
        )
        return
    
    chat_id = message.chat.id
    text = message.text.strip()
    
    # /textforce 0 - O'chirish
    if text == "/textforce 0":
        await set_custom_text(chat_id, "")
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="GURUHGA QO'SHISH ✅", url="https://t.me/HisoblaydiProbot?startgroup=true")]
        ])
        
        await message.answer(
            "Matn o'chirildi ✅",
            reply_markup=keyboard
        )
        return
    
    # /textforce [matn]
    if len(text) > 11:  # "/textforce " = 11 ta belgi
        custom_text = text[11:].strip()  # "/textforce " dan keyingi qism
        
        # ✅ 500 BELGI LIMIT
        if len(custom_text) > 500:
            await message.answer(
                f"‼️ <b>Matn juda uzun Iltimos, qisqartiring!</b>",
                parse_mode="HTML"
            )
            return
        
        await set_custom_text(chat_id, custom_text)
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="GURUHGA QO'SHISH ✅", url="https://t.me/HisoblaydiProbot?startgroup=true")]
        ])
        
        await message.answer(
            f"✅ <b>Custom Matn o'rnatildi!</b>\n\n"
            f"O'chirish: <code>/textforce 0</code>",
            parse_mode="HTML",
            reply_markup=keyboard
        )
    else:
        # ✅ Xato: Matn yo'q (REPLY TO ADMIN)
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="GURUHGA QO'SHISH ✅", url="https://t.me/HisoblaydiProbot?startgroup=true")]
        ])
        
        await message.reply(
            "❌ <b>Matn kiriting!</b>\n\n"
            "🔰 Namuna: <code>/textforce Salom dunyo!</code>",
            parse_mode="HTML",
            reply_markup=keyboard
        )

# =====================================
# /text_time - XABAR O'CHISH VAQTI
# =====================================

@router.message(Command("text_time"))
async def text_time_cmd(message: Message):
    """Xabar o'chish vaqtini sozlash"""
    
    # ✅ Guruh tekshiruvi
    if not await require_group(message):
        return
    
    # ✅ Admin tekshiruvi (mention bilan)
    if not await is_admin(message):
        user = message.from_user
        user_mention = f'<a href="tg://user?id={user.id}">{user.full_name}</a>'
        await message.answer(
            f" {user_mention} <b>Ushbu buyruq faqat adminlar uchun ishlaydi!</b>",
            parse_mode="HTML"
        )
        return
    
    chat_id = message.chat.id
    
    # Hozirgi vaqt
    current_time = await get_delete_time(chat_id)
    current_min = current_time // 60
    
    # ✅ TUGMALAR
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="1 min" + (" ✅" if current_min == 1 else ""),
                callback_data="time:60"
            ),
            InlineKeyboardButton(
                text="2 min" + (" ✅" if current_min == 2 else ""),
                callback_data="time:120"
            )
        ],
        [
            InlineKeyboardButton(
                text="5 min" + (" ✅" if current_min == 5 else ""),
                callback_data="time:300"
            ),
            InlineKeyboardButton(
                text="10 min" + (" ✅" if current_min == 10 else ""),
                callback_data="time:600"
            )
        ],
        [
            InlineKeyboardButton(
                text="❌",
                callback_data="time:cancel"
            )
        ]
    ])
    
    await message.answer(
        f"⏱ <b>Matn avtomatik o'chish vaqti:</b>",
        parse_mode="HTML",
        reply_markup=keyboard
    )

# =====================================
# /deforce - MA'LUMOTNI TOZALASH + IMTIYOZNI O'CHIRISH
# =====================================

@router.message(Command("deforce"))
async def deforce_cmd(message: Message):
    """Majburiy odam qo'shish ma'lumotini tozalash + imtiyozni o'chirish"""
    
    # ✅ Guruh tekshiruvi
    if not await require_group(message):
        return
    
    # ✅ Admin tekshiruvi (mention bilan)
    if not await is_admin(message):
        user = message.from_user
        user_mention = f'<a href="tg://user?id={user.id}">{user.full_name}</a>'
        await message.answer(
            f" {user_mention} <b>Ushbu buyruq faqat adminlar uchun ishlaydi!</b>",
            parse_mode="HTML"
        )
        return
    
    chat_id = message.chat.id
    
    # User ID olish
    user_id, user = await get_user_id_from_message(message)
    
    # ✅ Xato: Foydalanuvchi tanlanmagan (REPLY TO ADMIN)
    if not user_id:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="GURUHGA QO'SHISH ✅", url="https://t.me/HisoblaydiProbot?startgroup=true")]
        ])
        
        await message.reply(
            "<b>Guruhda kimnidir majburiy odam qo'shish ma'lumotlarini tozalash uchun /deforce buyrug'ini kimningdir xabariga reply qilib yuboring yoki /deforce buyrug'iga qo'shimcha do'stingiz ID sini qo'shib yuboring!</b>\n\n"
            "🔰 Namuna: <code>/deforce 7286556487</code> yoki reply bilan",
            parse_mode="HTML",
            reply_markup=keyboard
        )
        return
    
    # Ma'lumotni tozalash
    await reset_user_count(chat_id, user_id)
    
    # ✅ IMTIYOZNI O'CHIRISH
    await remove_exemption(chat_id, user_id)
    
    if user:
        user_mention = f'<a href="tg://user?id={user_id}">{user.full_name}</a>'
    else:
        user_mention = f"ID: {user_id}"
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="GURUHGA QO'SHISH ✅", url="https://t.me/HisoblaydiProbot?startgroup=true")]
    ])
    
    await message.answer(
        f"{user_mention} <b>ushbu foydalanuvchidan majburiy odam qo'shish ma'lumotlari tozalandi!</b>",
        parse_mode="HTML",
        reply_markup=keyboard
    )

# =====================================
# /plus - BAL O'TKAZISH
# =====================================

@router.message(Command("plus"))
async def plus_cmd(message: Message):
    """O'z ballarini boshqa foydalanuvchiga o'tkazish"""
    
    # ✅ Guruh tekshiruvi
    if not await require_group(message):
        return
    
    # ✅ ADMIN EMAS! Oddiy foydalanuvchilar ham ishlatishi mumkin
    
    chat_id = message.chat.id
    from_user_id = message.from_user.id
    
    # User ID olish
    to_user_id, to_user = await get_user_id_from_message(message)
    
    # ✅ Xato: Foydalanuvchi tanlanmagan (REPLY TO ADMIN)
    if not to_user_id:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="GURUHGA QO'SHISH ✅", url="https://t.me/HisoblaydiProbot?startgroup=true")]
        ])
        
        await message.reply(
            "<b>Xato! /plus so'zidan keyin sherigiz idisini yozib yuboring</b>\n\n"
            "Namuna: <code>/plus 7286556487</code> yoki reply bilan <code>/plus 5</code>",
            parse_mode="HTML",
            reply_markup=keyboard
        )
        return
    
    # Bal sonini olish
    text = message.text.strip()
    parts = text.split()
    
    # /plus [reply] [son]
    if message.reply_to_message and len(parts) >= 2:
        try:
            amount = int(parts[1])
        except ValueError:
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="GURUHGA QO'SHISH ✅", url="https://t.me/HisoblaydiProbot?startgroup=true")]
            ])
            
            await message.reply(
                "<b>Faqat raqam kiriting!</b>\n\n"
                "Namuna: <code>/plus 7286556487</code> yoki reply bilan <code>/plus 5</code>",
                parse_mode="HTML",
                reply_markup=keyboard
            )
            return
    
    # /plus [id] [son]
    elif len(parts) >= 3:
        try:
            amount = int(parts[2])
        except ValueError:
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="GURUHGA QO'SHISH ✅", url="https://t.me/HisoblaydiProbot?startgroup=true")]
            ])
            
            await message.reply(
                "<b>Faqat raqam kiriting!</b>\n\n"
                "Namuna: <code>/plus 7286556487</code> yoki reply bilan <code>/plus 5</code>",
                parse_mode="HTML",
                reply_markup=keyboard
            )
            return
    else:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="GURUHGA QO'SHISH ✅", url="https://t.me/HisoblaydiProbot?startgroup=true")]
        ])
        
        await message.reply(
            "<b>Bal sonini kiriting!</b>\n\n"
            "Namuna: <code>/plus 7286556487</code> yoki reply bilan <code>/plus 5</code>",
            parse_mode="HTML",
            reply_markup=keyboard
        )
        return
    
    # Ballarni tekshirish
    from_balance = await get_my_count(chat_id, from_user_id)
    
    if from_balance < amount:
        await message.answer(
            f"🚫 <b>Yetarli bal yo'q!</b>📊 <b>Sizning balingiz: {from_balance} Bal! 💰 Kerak: {amount} Bal!</b>",
            parse_mode="HTML"
        )
        return
    
    # O'tkazish
    await transfer_balance(chat_id, from_user_id, to_user_id, amount)
    
    # Mention
    from_user = message.from_user
    from_mention = f'<a href="tg://user?id={from_user_id}">{from_user.full_name}</a>'
    
    if to_user:
        to_mention = f'<a href="tg://user?id={to_user_id}">{to_user.full_name}</a>'
    else:
        to_mention = f"ID: {to_user_id}"
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="GURUHGA QO'SHISH ✅", url="https://t.me/HisoblaydiProbot?startgroup=true")]
    ])
    
    await message.answer(
        f"✅ <b>Bal o'tkazildi!</b>👤 {from_mention} → {to_mention} <b>💰 Miqdor: <b>{amount} Bal!</b>",
        parse_mode="HTML",
        reply_markup=keyboard
    )

# =====================================
# /priv - IMTIYOZ BERISH
# =====================================

@router.message(Command("priv"))
async def priv_cmd(message: Message):
    """Foydalanuvchiga imtiyoz berish"""
    
    # ✅ Guruh tekshiruvi
    if not await require_group(message):
        return
    
    # ✅ Admin tekshiruvi (mention bilan)
    if not await is_admin(message):
        user = message.from_user
        user_mention = f'<a href="tg://user?id={user.id}">{user.full_name}</a>'
        await message.answer(
            f" {user_mention} <b>Ushbu buyruq faqat adminlar uchun ishlaydi!</b>",
            parse_mode="HTML"
        )
        return
    
    chat_id = message.chat.id
    
    # User ID olish
    user_id, user = await get_user_id_from_message(message)
    
    # ✅ Xato: Foydalanuvchi tanlanmagan (REPLY TO ADMIN)
    if not user_id:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="GURUHGA QO'SHISH ✅", url="https://t.me/HisoblaydiProbot?startgroup=true")]
        ])
        
        await message.reply(
            "<b>Guruhda kimgadir imtiyoz berish uchun /priv buyrug'ini kimningdir xabariga reply qilib yuboring yoki /priv buyrug'iga qo'shimcha do'stingiz ID sini qo'shib yuboring!</b>\n\n"
            "Namuna: <code>/priv 7286556487</code> yoki reply bilan!",
            parse_mode="HTML",
            reply_markup=keyboard
        )
        return
    
    # Imtiyoz berish
    await add_exemption(chat_id, user_id)
    
    # Unmute
    try:
        permissions = ChatPermissions(
            can_send_messages=True,
            can_send_media_messages=True,
            can_send_polls=True,
            can_send_other_messages=True,
            can_add_web_page_previews=True
        )
        await message.bot.restrict_chat_member(chat_id, user_id, permissions)
    except:
        pass
    
    if user:
        user_mention = f'<a href="tg://user?id={user_id}">{user.full_name}</a>'
    else:
        user_mention = f"ID: {user_id}"
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="GURUHGA QO'SHISH ✅", url="https://t.me/HisoblaydiProbot?startgroup=true")]
    ])
    
    await message.answer(
        f"{user_mention} ga imtiyoz berildi.",
        parse_mode="HTML",
        reply_markup=keyboard
    )

# =====================================
# /clean - 0 GA TUSHIRISH
# =====================================

@router.message(Command("clean"))
async def clean_cmd(message: Message):
    """Foydalanuvchini 0 ga tushirish"""
    
    # ✅ Guruh tekshiruvi
    if not await require_group(message):
        return
    
    # ✅ Admin tekshiruvi (mention bilan)
    if not await is_admin(message):
        user = message.from_user
        user_mention = f'<a href="tg://user?id={user.id}">{user.full_name}</a>'
        await message.answer(
            f" {user_mention} <b>Ushbu buyruq faqat adminlar uchun ishlaydi!</b>",
            parse_mode="HTML"
        )
        return
    
    # ✅ Xato: Reply yo'q (REPLY TO ADMIN)
    if not message.reply_to_message:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="GURUHGA QO'SHISH ✅", url="https://t.me/HisoblaydiProbot?startgroup=true")]
        ])
        
        await message.reply(
            "<b>Guruhga odam qo'shgan foydalanuvchini alohida malumotini tozalash uchun (reply) qilib shu foydalanuvchiga /clean so'zini yuboring</b>",
            parse_mode="HTML",
            reply_markup=keyboard
        )
        return
    
    chat_id = message.chat.id
    user_id = message.reply_to_message.from_user.id
    user = message.reply_to_message.from_user
    
    # 0 ga tushirish
    await reset_user_count(chat_id, user_id)
    
    user_mention = f'<a href="tg://user?id={user_id}">{user.full_name}</a>'
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="GURUHGA QO'SHISH ✅", url="https://t.me/HisoblaydiProbot?startgroup=true")]
    ])
    
    await message.answer(
        f"<b>{user_mention}ni Guruhdagi ma'lumoti tozalandi! 🗑</b>",
        parse_mode="HTML",
        reply_markup=keyboard
    )

# =====================================
# /delson - HAMMASINI O'CHIRISH
# =====================================

@router.message(Command("delson"))
async def delson_cmd(message: Message):
    """Barcha hisoblarni o'chirish"""
    
    # ✅ Guruh tekshiruvi
    if not await require_group(message):
        return
    
    # ✅ Admin tekshiruvi (mention bilan)
    if not await is_admin(message):
        user = message.from_user
        user_mention = f'<a href="tg://user?id={user.id}">{user.full_name}</a>'
        await message.answer(
            f" {user_mention} <b>Ushbu buyruq faqat adminlar uchun ishlaydi!</b>",
            parse_mode="HTML"
        )
        return
    
    chat_id = message.chat.id
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ HA", callback_data=f"confirm_delete:{chat_id}"),
            InlineKeyboardButton(text="❌ YO'Q", callback_data="cancel_delete")
        ]
    ])
    
    await message.answer(
        "👥 <b>Guruhda barcha odam qo'shgan foydalanuvchilarni ma'lumotlari tozalanib yuborilsinmi? 🗑</b>",
        parse_mode="HTML",
        reply_markup=keyboard
    )

# =====================================
# /bal - BAL QO'SHISH
# =====================================

@router.message(Command("bal"))
async def bal_cmd(message: Message):
    """Foydalanuvchiga bal qo'shish"""
    
    # ✅ Guruh tekshiruvi
    if not await require_group(message):
        return
    
    # ✅ Admin tekshiruvi (mention bilan)
    if not await is_admin(message):
        user = message.from_user
        user_mention = f'<a href="tg://user?id={user.id}">{user.full_name}</a>'
        await message.answer(
            f" {user_mention} <b>Ushbu buyruq faqat adminlar uchun ishlaydi!</b>",
            parse_mode="HTML"
        )
        return
    
    # ✅ Xato: Reply yo'q (REPLY TO ADMIN)
    if not message.reply_to_message:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="GURUHGA QO'SHISH ✅", url="https://t.me/HisoblaydiProbot?startgroup=true")]
        ])
        
        await message.reply(
            "<b>Xato! /bal so'zidan keyin foydalanuvchi idisini yozib yuboring</b>\n\n"
            "<b>Namuna: <code>/bal 7286556487</code> reply bilan <code>/bal 10</code> </b>",
            parse_mode="HTML",
            reply_markup=keyboard
        )
        return
    
    text = message.text.strip()
    parts = text.split()
    
    # ✅ Xato: Bal soni yo'q (REPLY TO ADMIN)
    if len(parts) < 2:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="GURUHGA QO'SHISH ✅", url="https://t.me/HisoblaydiProbot?startgroup=true")]
        ])
        
        await message.reply(
            "<b>Bal sonini kiriting! Namuna:<code>/bal 10</code> </b>",
            parse_mode="HTML",
            reply_markup=keyboard
        )
        return
    
    try:
        bonus = int(parts[1])
    except:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="GURUHGA QO'SHISH ✅", url="https://t.me/HisoblaydiProbot?startgroup=true")]
        ])
        
        await message.reply(
            "<b>Bal sonini kiriting! Namuna:<code>/bal 10</code> </b>",
            parse_mode="HTML",
            reply_markup=keyboard
        )
        return
    
    chat_id = message.chat.id
    target_user_id = message.reply_to_message.from_user.id
    target_user = message.reply_to_message.from_user
    
    await add_bonus(chat_id, target_user_id, bonus)
    
    user_mention = f'<a href="tg://user?id={target_user_id}">{target_user.full_name}</a>'
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="GURUHGA QO'SHISH ✅", url="https://t.me/HisoblaydiProbot?startgroup=true")]
    ])
    
    await message.answer(
        f"<b>{user_mention}ga Bal qo'shildi!</b>",
        parse_mode="HTML",
        reply_markup=keyboard
    )

# =====================================
# CALLBACK HANDLERS
# =====================================

@router.callback_query(F.data.startswith("req:"))
async def req_callback(callback: CallbackQuery):
    """Tugma bosilganda (son tanlash)"""
    
    try:
        data = callback.data
        
        if data == "req:cancel":
            await callback.message.delete()
            await callback.answer("❌ Bekor qilindi")
            return
        
        count = int(data.split(":")[1])
        chat_id = callback.message.chat.id
        user_id = callback.from_user.id
        
        # Admin tekshiruvi
        member = await callback.bot.get_chat_member(chat_id, user_id)
        if member.status not in ["creator", "administrator"]:
            await callback.answer("❌ Siz admin emassiz!", show_alert=True)
            return
        
        # Kanal tekshiruvi
        if count > 0 and await has_active_channels(chat_id):
            await callback.answer("❌ Avval kanallarni o'chiring! /unlink", show_alert=True)
            return
        
        await set_required_invites(chat_id, count)
        
        # Xabar yangilash
        if count == 0:
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="📹 Video qo'llanma", url="https://t.me/c/2038493028/4")]
            ])
            
            await callback.message.edit_text(
                "👥 <b>ODAM QO'SHISH TOXTADI ❌</b>\n\n"
                "✅ <b>Barcha cheklovlar olib tashlandi!</b>",
                parse_mode="HTML",
                reply_markup=keyboard
            )
            
            await callback.answer("✅ O'chirildi!")
            await asyncio.sleep(10)
            try:
                await callback.message.delete()
            except:
                pass
        else:
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="📹 Video qo'llanma", url="https://t.me/c/2038493028/4")]
            ])
            
            await callback.message.edit_text(
                f"👥 <b>ODAM QO'SHISH YOQILDI ✅</b>\n\n"
                f"<b>TARIF: {count} ta!</b>",
                parse_mode="HTML",
                reply_markup=keyboard
            )
            
            await callback.answer(f"✅ {count} ta belgilandi!")
            await asyncio.sleep(10)
            try:
                await callback.message.delete()
            except:
                pass
    
    except Exception as e:
        await callback.answer("❌ Xatolik!", show_alert=True)
        print(f"Req callback error: {e}")

@router.callback_query(F.data.startswith("unlink_channel:"))
async def unlink_channel_callback(callback: CallbackQuery):
    """Kanalni o'chirish"""
    
    try:
        channel_id = int(callback.data.split(":")[1])
        chat_id = callback.message.chat.id
        user_id = callback.from_user.id
        
        # Admin tekshiruvi
        member = await callback.bot.get_chat_member(chat_id, user_id)
        if member.status not in ["creator", "administrator"]:
            await callback.answer("❌ Siz admin emassiz!", show_alert=True)
            return
        
        # O'chirish
        await remove_channel(channel_id)
        
        # Yangilash
        channels = await get_channels(chat_id)
        
        if not channels:
            await callback.message.edit_text("✅ Barcha kanallar o'chirildi!")
            await callback.answer("O'chirildi!")
            return
        
        # Yangi keyboard
        keyboard_rows = []
        for ch_id, username in channels:
            keyboard_rows.append([
                InlineKeyboardButton(text=f"👉 @{username}", url=f"https://t.me/{username}"),
                InlineKeyboardButton(text="❌", callback_data=f"unlink_channel:{ch_id}")
            ])
        
        keyboard_rows.append([
            InlineKeyboardButton(text="❌", callback_data="close_unlink")
        ])
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_rows)
        
        await callback.message.edit_text(
            f"<b>Qaysi kanalni o'chirmoqchisiz?</b>",
            parse_mode="HTML",
            reply_markup=keyboard
        )
        
        await callback.answer("✅ O'chirildi!")
    
    except Exception as e:
        await callback.answer("❌ Xatolik!", show_alert=True)
        print(f"Unlink error: {e}")

@router.callback_query(F.data == "close_unlink")
async def close_unlink_callback(callback: CallbackQuery):
    """Xabarni o'chirish"""
    
    try:
        chat_id = callback.message.chat.id
        user_id = callback.from_user.id
        
        # Admin tekshiruvi
        member = await callback.bot.get_chat_member(chat_id, user_id)
        if member.status not in ["creator", "administrator"]:
            await callback.answer("❌ Siz admin emassiz!", show_alert=True)
            return
        
        await callback.message.delete()
        await callback.answer("✅ Xabar o'chirildi")
    
    except Exception as e:
        await callback.answer("❌ Xatolik!", show_alert=True)

# =====================================
# CALLBACK: VAQT TANLASH
# =====================================

@router.callback_query(F.data.startswith("time:"))
async def time_callback(callback: CallbackQuery):
    """Vaqt tugmasi bosilganda"""
    
    try:
        data = callback.data
        
        # Bekor qilish
        if data == "time:cancel":
            await callback.message.delete()
            await callback.answer("❌ Bekor qilindi")
            return
        
        # Vaqt olish
        seconds = int(data.split(":")[1])
        minutes = seconds // 60
        
        chat_id = callback.message.chat.id
        user_id = callback.from_user.id
        
        # Admin tekshiruvi
        member = await callback.bot.get_chat_member(chat_id, user_id)
        if member.status not in ["creator", "administrator"]:
            await callback.answer("❌ Siz admin emassiz!", show_alert=True)
            return
        
        # Vaqtni saqlash
        await set_delete_time(chat_id, seconds)
        
        # Yangi keyboard
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [
                InlineKeyboardButton(
                    text="1 min" + (" ✅" if minutes == 1 else ""),
                    callback_data="time:60"
                ),
                InlineKeyboardButton(
                    text="2 min" + (" ✅" if minutes == 2 else ""),
                    callback_data="time:120"
                )
            ],
            [
                InlineKeyboardButton(
                    text="5 min" + (" ✅" if minutes == 5 else ""),
                    callback_data="time:300"
                ),
                InlineKeyboardButton(
                    text="10 min" + (" ✅" if minutes == 10 else ""),
                    callback_data="time:600"
                )
            ],
            [
                InlineKeyboardButton(
                    text="❌",
                    callback_data="time:cancel"
                )
            ]
        ])
        
        # Xabarni yangilash
        await callback.message.edit_text(
            f"⏱ <b>Matn avtomatik o'chish vaqti:</b>",
            parse_mode="HTML",
            reply_markup=keyboard
        )
        
        await callback.answer(f"✅ {minutes} daqiqa belgilandi!")
    
    except Exception as e:
        await callback.answer("❌ Xatolik!", show_alert=True)
        print(f"Time callback error: {e}")