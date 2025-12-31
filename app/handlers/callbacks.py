from aiogram import Router, F
from aiogram.types import CallbackQuery

from app.db import delete_all_counts

router = Router()

# =====================================
# DELETE TASDIQ CALLBACK
# =====================================

@router.callback_query(F.data.startswith("confirm_delete:"))
async def confirm_delete_callback(callback: CallbackQuery):
    """Barcha ma'lumotni o'chirishni tasdiqlash"""
    
    try:
        # Chat ID ni parse qilish
        chat_id_str = callback.data.split(":")[1]  # "confirm_delete:123" dan "123" ni olish
        chat_id = int(chat_id_str)
        
        # Admin tekshiruvi
        member = await callback.bot.get_chat_member(chat_id, callback.from_user.id)
        is_admin = member.status in ["creator", "administrator"]
        
        if not is_admin:
            await callback.answer("❌ Siz admin emassiz!", show_alert=True)
            return
        
        # Barcha ma'lumotni o'chirish
        await delete_all_counts(chat_id)
        
        # Xabarni yangilash
        await callback.message.edit_text(
            "🗑 <b>Barcha ma'lumotlar o'chirildi!</b>\n\n"
            "✅ Guruh statistikasi tozalandi.",
            parse_mode="HTML"
        )
        
        await callback.answer("✅ O'chirildi!", show_alert=False)
        
    except Exception as e:
        await callback.answer(f"❌ Xatolik: {str(e)}", show_alert=True)
        print(f"Delete callback xato: {str(e)}")

@router.callback_query(F.data == "cancel_delete")
async def cancel_delete_callback(callback: CallbackQuery):
    """O'chirishni bekor qilish"""
    
    await callback.message.edit_text(
        "❌ <b>Bekor qilindi!</b>\n\n"
        "Ma'lumotlar saqlab qolindi.",
        parse_mode="HTML"
    )
    
    await callback.answer("Bekor qilindi", show_alert=False)

@router.callback_query(F.data == "setup_group")
async def setup_group_callback(callback: CallbackQuery):
    """Guruhni sozlash tugmasi"""
    
    await callback.answer(
        "ℹ️ Guruhni sozlash uchun /guruh buyrug'ini yuboring!",
        show_alert=True
    )