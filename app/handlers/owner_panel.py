from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from datetime import datetime
import asyncio

from app.db import (
    get_total_users, get_active_users, get_inactive_users,
    get_users_joined_in_period, get_new_users_today,
    get_total_groups, get_active_groups,
    get_groups_joined_in_period, get_new_groups_today,
    get_all_users, get_all_groups
)

router = Router()

# =====================================
# OWNER ID
# =====================================

OWNER_ID = 7286556487  # ✅ O'zgartiring!

# =====================================
# FSM STATES
# =====================================

class BroadcastStates(StatesGroup):
    choosing_target = State()
    choosing_type = State()
    waiting_for_message = State()

# =====================================
# KEYBOARDS
# =====================================

def get_main_keyboard():
    """Admin panel klaviatura (PASTDA, O'ZGARMAS)"""
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📊 Statistika"), KeyboardButton(text="📨 Xabar yuborish")],
            [KeyboardButton(text="💬 Reklamalar"), KeyboardButton(text="📝 Post matnlari")],
            [KeyboardButton(text="📰 Xabar matnlari"), KeyboardButton(text="🎨 Reklama havolalari")]
        ],
        resize_keyboard=True
    )
    return keyboard

def get_target_inline_keyboard():
    """Target (TEPADA)"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="👤 Userlarga", callback_data="panel_target_users"),
            InlineKeyboardButton(text="👥 Guruhlarga", callback_data="panel_target_groups")
        ],
        [InlineKeyboardButton(text="🔙 Orqaga", callback_data="panel_cancel")]
    ])
    return keyboard

def get_type_inline_keyboard():
    """Type (TEPADA)"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="📄 Oddiy", callback_data="panel_type_copy"),
            InlineKeyboardButton(text="↗️ Forward", callback_data="panel_type_forward")
        ],
        [InlineKeyboardButton(text="🔙 Orqaga", callback_data="panel_back_target")]
    ])
    return keyboard

def get_cancel_inline_keyboard():
    """Cancel (TEPADA)"""
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="❌ Bekor qilish", callback_data="panel_cancel")]
    ])
    return keyboard

# =====================================
# HELPER
# =====================================

async def is_owner(user_id: int) -> bool:
    return user_id == OWNER_ID

# =====================================
# /panel - ADMIN PANEL
# =====================================

@router.message(Command("panel"))
async def admin_panel_cmd(message: Message, state: FSMContext):
    """Admin panel"""
    
    if not await is_owner(message.from_user.id):
        await message.answer("❌ Bu buyruq faqat owner uchun!")
        return
    
    await state.clear()
    
    text = (
        "🎛 <b>ADMIN PANEL</b>\n\n"
        "Quyidagi tugmalardan birini tanlang:"
    )
    
    await message.answer(
        text,
        parse_mode="HTML",
        reply_markup=get_main_keyboard()
    )

# =====================================
# STATISTIKA
# =====================================

@router.message(F.text == "📊 Statistika")
async def show_statistics(message: Message):
    """Statistika"""
    
    if not await is_owner(message.from_user.id):
        return
    
    # Statistika yig'ish
    total_users = await get_total_users()
    active_users = await get_active_users()
    inactive_users = await get_inactive_users()
    
    users_week = await get_users_joined_in_period(7)
    users_month = await get_users_joined_in_period(30)
    new_users_today = await get_new_users_today()
    
    total_groups = await get_total_groups()
    active_groups = await get_active_groups()
    
    groups_week = await get_groups_joined_in_period(7)
    groups_month = await get_groups_joined_in_period(30)
    new_groups_today = await get_new_groups_today()
    
    # Hisoblash
    users_today_change = f"+ {new_users_today}" if new_users_today > 0 else "0"
    groups_today_change = f"+ {new_groups_today}" if new_groups_today > 0 else "0"
    
    # ✅ TO'G'RI FORMAT
    text = f"""📊 <b>STATISTIKA</b>

<b>🧑🏻‍💻 Botdagi obunachilar:</b>
├ Obunachilar soni: {total_users} ta ({users_today_change})
├ Faol obunachilar: {active_users} ta
├ Tark etganlar: {inactive_users} ta

📈 Obunachilar qo'shilishi
├ Oxirgi 7 kun: +{users_week} obunachi
└ Oxirgi 30 kun: +{users_month} obunachi

<b>👥 GURUHLAR:</b>
├ Faol guruhlar: {active_groups} ta ({groups_today_change})
├ 1 haftada: {groups_week} ta
└ 1 oyda: {groups_month} ta

📅 <i>{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</i>"""
    
    await message.answer(text, parse_mode="HTML")

# =====================================
# XABAR YUBORISH - BOSHLASH
# =====================================

@router.message(F.text == "📨 Xabar yuborish")
async def start_broadcast(message: Message, state: FSMContext):
    """Xabar yuborish"""
    
    if not await is_owner(message.from_user.id):
        return
    
    await state.set_state(BroadcastStates.choosing_target)
    
    await message.answer(
        "📨 <b>XABAR YUBORISH</b>\n\n"
        "Qayerga yuborish kerak?",
        parse_mode="HTML",
        reply_markup=get_target_inline_keyboard()
    )

# =====================================
# TARGET TANLASH
# =====================================

@router.callback_query(F.data.in_(["panel_target_users", "panel_target_groups"]))
async def choose_target_callback(callback: CallbackQuery, state: FSMContext):
    """Target"""
    
    if not await is_owner(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q!", show_alert=True)
        return
    
    target = "users" if callback.data == "panel_target_users" else "groups"
    await state.update_data(target=target)
    await state.set_state(BroadcastStates.choosing_type)
    
    target_text = "userlarga" if target == "users" else "guruhlarga"
    
    await callback.message.edit_text(
        f"📨 <b>Xabar yuborish bo'limidasiz:</b>\n\n"
        f"<i>Foydalanuvchilarga yuboradigan xabar turini tanglang.</i>",
        parse_mode="HTML",
        reply_markup=get_type_inline_keyboard()
    )
    await callback.answer()

# =====================================
# TYPE TANLASH
# =====================================

@router.callback_query(F.data.in_(["panel_type_copy", "panel_type_forward"]))
async def choose_type_callback(callback: CallbackQuery, state: FSMContext):
    """Type"""
    
    if not await is_owner(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q!", show_alert=True)
        return
    
    broadcast_type = "copy" if callback.data == "panel_type_copy" else "forward"
    await state.update_data(broadcast_type=broadcast_type)
    
    data = await state.get_data()
    target = data.get("target")
    
    await state.set_state(BroadcastStates.waiting_for_message)
    
    target_text = "userlarga" if target == "users" else "guruhlarga"
    type_text = "copy" if broadcast_type == "copy" else "forward"
    
    await callback.message.edit_text(
        f"📝 <b>XABAR YUBORING</b>\n\n"
        f"Xabarni yuboring (matn, rasm, video, tugmalar...)\n\n"
        f"Xabar {target_text} {type_text} yuboriladi.",
        parse_mode="HTML",
        reply_markup=get_cancel_inline_keyboard()
    )
    await callback.answer()

# =====================================
# XABARNI QABUL QILIB YUBORISH
# =====================================

@router.message(BroadcastStates.waiting_for_message)
async def receive_and_broadcast(message: Message, state: FSMContext):
    """Broadcast"""
    
    if not await is_owner(message.from_user.id):
        return
    
    data = await state.get_data()
    target = data.get("target")
    broadcast_type = data.get("broadcast_type")
    
    # Recipients
    if target == "users":
        recipients = await get_all_users()
        target_name = "userlarga"
    else:
        recipients = await get_all_groups()
        target_name = "guruhlarga"
    
    if not recipients:
        await message.answer(
            "⚠️ Ro'yxat bo'sh!",
            parse_mode="HTML"
        )
        await state.clear()
        return
    
    type_name = "copy" if broadcast_type == "copy" else "forward"
    
    # Progress
    progress_msg = await message.answer(
        f"📨 <b>YUBORILMOQDA...</b>\n\n"
        f"📊 Jami: {len(recipients)}\n"
        f"✅ Yuborildi: 0\n"
        f"❌ Xato: 0\n"
        f"⏳ Jarayon: 0%",
        parse_mode="HTML"
    )
    
    success = 0
    failed = 0
    last_update_time = datetime.now()
    
    # Send
    for idx, recipient in enumerate(recipients, 1):
        recipient_id = recipient[0]
        
        try:
            if broadcast_type == "copy":
                await message.bot.copy_message(
                    chat_id=recipient_id,
                    from_chat_id=message.chat.id,
                    message_id=message.message_id,
                    reply_markup=message.reply_markup
                )
            else:
                await message.forward(recipient_id)
            
            success += 1
        except Exception as e:
            failed += 1
            # Faqat bot emas xatolarni log qilish
            if "bots can't send messages to bots" not in str(e):
                print(f"Broadcast error to {recipient_id}: {e}")
        
        # Update progress (har 3 sekundda)
        current_time = datetime.now()
        time_diff = (current_time - last_update_time).total_seconds()
        
        update_interval = 10 if target == "users" else 5
        
        if (idx % update_interval == 0 or idx == len(recipients)) and time_diff >= 3:
            progress = int((idx / len(recipients)) * 100)
            
            try:
                await progress_msg.edit_text(
                    f"📨 <b>YUBORILMOQDA...</b>\n\n"
                    f"📊 Jami: {len(recipients)}\n"
                    f"✅ Yuborildi: {success}\n"
                    f"❌ Xato: {failed}\n"
                    f"⏳ Jarayon: {progress}%",
                    parse_mode="HTML"
                )
                last_update_time = current_time
            except:
                pass
        
        # Rate limit
        await asyncio.sleep(0.05)
    
    # Final
    try:
        await progress_msg.edit_text(
            f"✅ <b>XABAR YUBORISH TUGADI!</b>\n\n"
            f"📊 Jami: {len(recipients)}\n"
            f"✅ Yuborildi: {success}\n"
            f"❌ Xato: {failed}\n"
            f"📍 Qayerga: {target_name}\n"
            f"📋 Qanday: {type_name}",
            parse_mode="HTML"
        )
    except:
        await message.answer(
            f"✅ <b>XABAR YUBORISH TUGADI!</b>\n\n"
            f"📊 Jami: {len(recipients)}\n"
            f"✅ Yuborildi: {success}\n"
            f"❌ Xato: {failed}\n"
            f"📍 Qayerga: {target_name}\n"
            f"📋 Qanday: {type_name}",
            parse_mode="HTML"
        )
    
    await state.clear()

# =====================================
# CALLBACKS - ORQAGA/BEKOR
# =====================================

@router.callback_query(F.data == "panel_back_target")
async def back_to_target(callback: CallbackQuery, state: FSMContext):
    """Orqaga - target tanlashga"""
    
    if not await is_owner(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q!", show_alert=True)
        return
    
    await state.set_state(BroadcastStates.choosing_target)
    
    await callback.message.edit_text(
        "📨 <b>XABAR YUBORISH</b>\n\n"
        "Qayerga yuborish kerak?",
        parse_mode="HTML",
        reply_markup=get_target_inline_keyboard()
    )
    await callback.answer()

@router.callback_query(F.data == "panel_cancel")
async def cancel_broadcast(callback: CallbackQuery, state: FSMContext):
    """Bekor qilish"""
    
    if not await is_owner(callback.from_user.id):
        await callback.answer("❌ Ruxsat yo'q!", show_alert=True)
        return
    
    await state.clear()
    
    await callback.message.edit_text(
        "❌ <b>Bekor qilindi</b>",
        parse_mode="HTML"
    )
    await callback.answer()

# =====================================
# PLACEHOLDER TUGMALAR
# =====================================

@router.message(F.text.in_([
    "💬 Reklamalar",
    "📝 Post matnlari", 
    "📰 Xabar matnlari", 
    "🎨 Reklama havolalari"
]))
async def placeholder_handlers(message: Message):
    """Placeholder"""
    
    if not await is_owner(message.from_user.id):
        return
    
    await message.answer("🚧 Bu funksiya ishlab chiqilmoqda...")