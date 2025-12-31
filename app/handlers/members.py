from aiogram import Router, F
from aiogram.types import Message, InlineKeyboardButton, InlineKeyboardMarkup, ChatPermissions, CallbackQuery, ChatMemberUpdated
from datetime import datetime, timedelta
import asyncio

from app.db import (
    add_member, get_my_count, get_required_invites,
    get_custom_text, get_delete_time,
    is_exempted,
    update_user, update_group, mark_group_inactive,
    get_channels
)

router = Router()

# =====================================
# BOT GURUHGA QO'SHILGANDA / CHIQGANDA
# =====================================

@router.my_chat_member()
async def bot_chat_member_update(update: ChatMemberUpdated):
    """Bot statusini kuzatish"""
    
    old_status = update.old_chat_member.status
    new_status = update.new_chat_member.status
    chat_id = update.chat.id
    
    # Bot guruhga QO'SHILDI
    if old_status in ["left"] and new_status in ["member", "administrator"]:
        # update_group() avtomatik chaqiriladi new_chat_members da
        print(f"✅ Bot guruhga qo'shildi: {chat_id} ({update.chat.title})")
    
    # Bot guruhdan CHIQARILDI yoki O'ZI CHIQDI
    elif old_status in ["member", "administrator"] and new_status in ["left", "kicked"]:
        await mark_group_inactive(chat_id)
        print(f"❌ Bot guruhdan chiqdi: {chat_id} ({update.chat.title})")

# =====================================
# YANGI A'ZO QO'SHILGANDA - ADMIN TEKSHIRUVI
# =====================================

@router.message(F.new_chat_members)
async def handle_new_members(message: Message):
    """Yangi a'zolar: bot yoki user"""
    if not message.new_chat_members:
        return

    chat_id = message.chat.id
    inviter = message.from_user
    inviter_id = inviter.id if inviter else None

    for member in message.new_chat_members:
        # BOT QO'SHILGAN BO'LSA
        if member.is_bot and member.id == (await message.bot.me()).id:
            # GURUHNI BAZAGA QO'SHISH
            try:
                member_count = await message.bot.get_chat_member_count(chat_id)
            except:
                member_count = 0
            
            await update_group(
                chat_id=chat_id,
                title=message.chat.title,
                username=message.chat.username,
                member_count=member_count
            )
            
            # ADMIN HUQUQINI TEKSHIRISH
            try:
                bot_member = await message.bot.get_chat_member(chat_id, member.id)
                is_admin = bot_member.status in ["administrator"]
            except:
                is_admin = False
            
            # ADMIN EMAS - OGOHLANTIRISH
            if not is_admin:
                keyboard = InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="📹 Video qo'llanma", url="https://t.me/FoydaliBotIar_tg/18")],
                    [InlineKeyboardButton(text="GURUHGA QO'SHISH", callback_data="setup_group")]
                ])
                
                await message.answer(
                    "⚠️ <b>Men Guruhga kim qancha odam qo'shganligini aytib beruvchi botman.</b>\n\n"
                    "<i>Bot orqali Guruhingizga istagancha odam yig'ib olishingiz mumkin, "
                    "video qo'llanmada ko'rsatilgan Botni ishlatish.</i>\n\n"
                    "<b>/help</b> - buyrugi orqali bot buyruqlari haqida ma'lumot olishingiz mumkin✅\n\n"
                    "⚠️ <b>Bot to'g'ri ishlashi uchun ADMIN huquqini berishingiz kerak</b>",
                    parse_mode="HTML",
                    reply_markup=keyboard
                )
            else:
                # ADMIN - TAYYOR XABARI
                await message.answer(
                    "✅ <b>BOT - GURUHGA ADMIN QILINDI</b>\n\n"
                    "👨‍💻 <i>Men bu Guruhda ishlaShga tayyorman !</i>",
                    parse_mode="HTML"
                )
            
            continue
        
        # ODDIY BOT BO'LSA
        if member.is_bot:
            continue
        
        # ODDIY USER QO'SHILGAN BO'LSA
        if inviter_id:
            await add_member(chat_id, inviter_id, inc=1)
        
        # SALOM XABARI
        user_mention = f'<a href="tg://user?id={member.id}">{member.first_name}</a>'
        
        welcome_msg = await message.answer(
            f"👋 <b>Xush kelibsiz, {user_mention}</b>",
            parse_mode="HTML"
        )
        
        await asyncio.sleep(40)
        try:
            await welcome_msg.delete()
        except:
            pass

# =====================================
# XABAR YUBORISHDA TEKSHIRISH
# =====================================

@router.message(F.text, F.chat.type.in_(["group", "supergroup"]))
async def check_restrictions(message: Message):
    """Majburiy odam qo'shish va kanal obunasi tekshiruvi"""
    
    # USER TRACKING
    if message.from_user:
        await update_user(
            user_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
            last_name=message.from_user.last_name
        )
    
    # GROUP TRACKING
    try:
        member_count = await message.bot.get_chat_member_count(message.chat.id)
    except:
        member_count = 0
    
    await update_group(
        chat_id=message.chat.id,
        title=message.chat.title,
        username=message.chat.username,
        member_count=member_count
    )
    
    chat_id = message.chat.id
    user_id = message.from_user.id
    user = message.from_user
    
    # Adminlar tekshirilmaydi
    try:
        member = await message.bot.get_chat_member(chat_id, user_id)
        if member.status in ["creator", "administrator"]:
            return
    except:
        pass
    
    # Imtiyozli foydalanuvchilar
    if await is_exempted(chat_id, user_id):
        return
    
    # KANAL OBUNASI
    channels = await get_channels(chat_id)
    
    if channels:
        not_subscribed = []
        
        for channel_id, channel_username in channels:
            try:
                member = await message.bot.get_chat_member(f"@{channel_username}", user_id)
                
                if member.status not in ["member", "administrator", "creator"]:
                    not_subscribed.append(channel_username)
            except:
                not_subscribed.append(channel_username)
        
        if not_subscribed:
            try:
                await message.delete()
            except:
                pass
            
            delete_time = await get_delete_time(chat_id)
            
            try:
                permissions = ChatPermissions(can_send_messages=False)
                until_date = datetime.now() + timedelta(seconds=delete_time)
                
                await message.bot.restrict_chat_member(
                    chat_id,
                    user_id,
                    permissions,
                    until_date=until_date
                )
            except Exception as e:
                print(f"Mute xato: {e}")
            
            keyboard_rows = []
            for ch_username in not_subscribed:
                try:
                    channel_info = await message.bot.get_chat(f"@{ch_username}")
                    channel_title = channel_info.title
                except:
                    channel_title = f"@{ch_username}"
                
                keyboard_rows.append([
                    InlineKeyboardButton(
                        text=f"{channel_title} ↗️",
                        url=f"https://t.me/{ch_username}"
                    )
                ])
            
            keyboard_rows.append([
                InlineKeyboardButton(
                    text="✅ Tekshirish",
                    callback_data=f"check_subscription_{user_id}"
                )
            ])
            
            keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_rows)
            
            user_mention = f'<a href="tg://user?id={user_id}">{user.full_name}</a>'
            custom_text = await get_custom_text(chat_id)
            group_name = message.chat.title
            
            main_text = (
                f"📛 {user_mention} <b>Kechirasiz!</b> <b>Guruhda yozish uchun quyidagi kanallarga a'zo bo'lishingiz kerak!</b>"
            )
            
            footer = f"\n\n<b>{custom_text}</b>"
            
            if custom_text and custom_text.strip():
                footer += f""
            
            text = main_text + footer
            
            sent = await message.answer(
                text,
                parse_mode="HTML",
                reply_markup=keyboard
            )
            
            await asyncio.sleep(delete_time)
            try:
                await sent.delete()
            except:
                pass
            
            return
    
    # MAJBURIY ODAM QO'SHISH
    required_invites, is_active = await get_required_invites(chat_id)
    
    if not is_active or required_invites == 0:
        return
    
    current_count = await get_my_count(chat_id, user_id)
    
    if current_count < required_invites:
        try:
            await message.delete()
        except:
            pass
        
        delete_time = await get_delete_time(chat_id)
        
        try:
            permissions = ChatPermissions(can_send_messages=False)
            until_date = datetime.now() + timedelta(seconds=delete_time)
            
            await message.bot.restrict_chat_member(
                chat_id,
                user_id,
                permissions,
                until_date=until_date
            )
        except Exception as e:
            print(f"Mute xato: {e}")
        
        custom_text = await get_custom_text(chat_id)
        
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✅ Odam qo'shdim", callback_data=f"check_invites_{user_id}")],
            [InlineKeyboardButton(text="👮  Imtiyoz berish", callback_data=f"grant_exemption_{user_id}")]
        ])
        
        user_mention = f'<a href="tg://user?id={user_id}">{user.full_name}</a>'
        group_name = message.chat.title
        
        main_text = (
            f"Kechirasiz! {user_mention} siz <code>{group_name}</code> guruhiga yozish uchun avval {required_invites} ta odam qo'shishingiz kerak!\n\n"
        )
        
        footer = f"<b>{custom_text}</b>"
        
        if custom_text and custom_text.strip():
            footer += f""
        
        text = main_text + footer
        
        sent = await message.answer(
            text,
            parse_mode="HTML",
            reply_markup=keyboard
        )
        
        await asyncio.sleep(delete_time)
        try:
            await sent.delete()
        except:
            pass

# =====================================
# SHAXSIY CHATDA USER TRACKING
# =====================================

@router.message(F.chat.type == "private")
async def track_private_users(message: Message):
    """Shaxsiy chatda user tracking"""
    if message.from_user:
        await update_user(
            user_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
            last_name=message.from_user.last_name
        )

# =====================================
# CALLBACK: OBUNA BO'LDIM
# =====================================

@router.callback_query(F.data.startswith("check_subscription_"))
async def check_subscription_callback(callback: CallbackQuery):
    """Kanal obunasini tekshirish"""
    user_id = int(callback.data.split("_")[2])
    
    if callback.from_user.id != user_id:
        await callback.answer("❌ Bu tugma siz uchun emas!", show_alert=True)
        return
    
    chat_id = callback.message.chat.id
    channels = await get_channels(chat_id)
    
    if not channels:
        try:
            await callback.message.delete()
        except:
            pass
        await callback.answer()
        return
    
    not_subscribed = []
    
    for channel_id, channel_username in channels:
        try:
            member = await callback.bot.get_chat_member(f"@{channel_username}", user_id)
            
            if member.status not in ["member", "administrator", "creator"]:
                not_subscribed.append(channel_username)
        except:
            not_subscribed.append(channel_username)
    
    if not_subscribed:
        await callback.answer(
            f"❌ Hali {len(not_subscribed)} ta kanalga obuna bo'lmagansiz!",
            show_alert=True
        )
    else:
        try:
            permissions = ChatPermissions(
                can_send_messages=True,
                can_send_media_messages=True,
                can_send_polls=True,
                can_send_other_messages=True,
                can_add_web_page_previews=True
            )
            await callback.bot.restrict_chat_member(chat_id, user_id, permissions)
        except:
            pass
        
        await callback.answer(
            "Siz hamma kanalga a'zo bo'ldingiz✅.\nRahmat😊",
            show_alert=True
        )
        
        try:
            await callback.message.delete()
        except:
            pass

# =====================================
# CALLBACK: ODAM QO'SHDIM
# =====================================

@router.callback_query(F.data.startswith("check_invites_"))
async def check_invites_callback(callback: CallbackQuery):
    """A'zolikni qayta tekshirish"""
    user_id = int(callback.data.split("_")[2])
    
    if callback.from_user.id != user_id:
        await callback.answer("❌ Bu tugma siz uchun emas!", show_alert=True)
        return
    
    chat_id = callback.message.chat.id
    
    if await is_exempted(chat_id, user_id):
        try:
            permissions = ChatPermissions(
                can_send_messages=True,
                can_send_media_messages=True,
                can_send_polls=True,
                can_send_other_messages=True,
                can_add_web_page_previews=True
            )
            await callback.bot.restrict_chat_member(chat_id, user_id, permissions)
        except:
            pass
        
        await callback.message.edit_text(
            f"<b>Sizga imtiyoz berilgan! Endi erkin yoza olasiz! 🎉</b>",
            parse_mode="HTML"
        )
        await callback.answer("✅ Imtiyoz!")
        return
    
    required_invites, is_active = await get_required_invites(chat_id)
    current_count = await get_my_count(chat_id, user_id)
    
    if current_count >= required_invites:
        try:
            permissions = ChatPermissions(
                can_send_messages=True,
                can_send_media_messages=True,
                can_send_polls=True,
                can_send_other_messages=True,
                can_add_web_page_previews=True
            )
            await callback.bot.restrict_chat_member(chat_id, user_id, permissions)
        except:
            pass
        
        await callback.message.edit_text(
            f"✅ <b>Tabriklaymiz!</b>\n\n"
            f"Siz {required_invites} ta odam qo'shdingiz.\n"
            f"Endi yoza olasiz! 🎉",
            parse_mode="HTML"
        )
    else:
        await callback.answer(
            f"❌ Hali {required_invites - current_count} ta odam qo'shishingiz kerak!",
            show_alert=True
        )

# =====================================
# CALLBACK: IMTIYOZ BERISH
# =====================================

@router.callback_query(F.data.startswith("grant_exemption_"))
async def grant_exemption_callback(callback: CallbackQuery):
    """Admin imtiyoz berish"""
    user_id = int(callback.data.split("_")[2])
    chat_id = callback.message.chat.id
    
    try:
        member = await callback.bot.get_chat_member(chat_id, callback.from_user.id)
        if member.status not in ["creator", "administrator"]:
            await callback.answer("❌ Siz admin emassiz!", show_alert=True)
            return
    except:
        await callback.answer("❌ Xatolik!", show_alert=True)
        return
    
    from app.db import add_exemption
    await add_exemption(chat_id, user_id)
    
    try:
        permissions = ChatPermissions(
            can_send_messages=True,
            can_send_media_messages=True,
            can_send_polls=True,
            can_send_other_messages=True,
            can_add_web_page_previews=True
        )
        await callback.bot.restrict_chat_member(chat_id, user_id, permissions)
    except:
        pass
    
    await callback.message.edit_text(
        f"<b>Imtiyoz berildi! Foydalanuvchi endi erkin yoza oladi.</b>",
        parse_mode="HTML"
    )
    await callback.answer("✅ Imtiyoz berildi!")

# =====================================
# GURUHNI SOZLASH
# =====================================

@router.callback_query(F.data == "setup_group")
async def setup_group_callback(callback: CallbackQuery):
    """Guruhni sozlash yo'riqnomasi"""
    await callback.message.edit_text(
        "🔧 <b>GURUHNI SOZLASH</b>\n\n"
        "<b>1. Botni admin qiling:</b>\n"
        "├ Guruh sozlamalariga o'ting\n"
        "├ 'Adminlar' bo'limini oching\n"
        "├ Botni admin qiling\n"
        "└ Barcha ruxsatlarni bering\n\n"
        "<b>2. Majburiy odam qo'shishni yoqing:</b>\n"
        "└ Buyruq: <code>/add 10</code> (10 ta odam)\n\n"
        "<b>3. Sozlamalar:</b>\n"
        "├ O'chirish: <code>/add off</code>\n"
        "├ Custom matn: <code>/textforce Salom</code>\n"
        "└ O'chirish vaqti: <code>/text_time</code>\n\n"
        "<b>Boshqa buyruqlar:</b>\n"
        "└ /help - To'liq qo'llanma",
        parse_mode="HTML"
    )
    await callback.answer()


