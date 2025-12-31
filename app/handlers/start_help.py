from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, InlineKeyboardButton, InlineKeyboardMarkup

router = Router()

# =====================================
# /start - BOSHLASH
# =====================================

@router.message(Command("start"))
async def start_cmd(message: Message):
    """Start komandasi (Shaxsiy va guruhda)"""
    
    user = message.from_user
    first_name = user.first_name
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📹 VIDEO QO'LLANMA", url="https://t.me/FoydaliBotIar_tg/18")],
        [InlineKeyboardButton(text="GURUHGA QO'SHISH ✅", url="https://t.me/HisoblaydiProbot?startgroup=true")]
    ])
    
    # ✅ FORMATLI TEXT (Rasm 2)
    await message.answer(
        f"🤖 <b>Botga xush kelibsiz, {first_name}</b>\n\n"
        f"<b>🎁 Men Guruhga kim qancha odam qo'shganligini aytib beruvchi botman.</b>\n\n"
        f"<i>Bot orqali Guruhingizga istagancha odam yig'ib olasiz vedia qo'llanmada ko'rsatilgan Botni ishlatish.</i>\n\n"
        f"/help - <i>buyrug'i orqali bot buyruqlari haqida ma'lumot olishingiz mumkin</i>✅\n\n"
        f"⚠️ <b>Bot to'g'ri ishlashi uchun ADMIN huquqini berishingiz kerak</b>",
        parse_mode="HTML",
        reply_markup=keyboard
    )

# =====================================
# /help - YORDAM
# =====================================

@router.message(Command("help"))
async def help_cmd(message: Message):
    """Yordam komandasi (Shaxsiy va guruhda)"""
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📹 VIDEO QO'LLANMA", url="https://t.me/FoydaliBotIar_tg/18")],
        [InlineKeyboardButton(text="GURUHGA QO'SHISH ✅", url="https://t.me/HisoblaydiProbot?startgroup=true")]
    ])
    
    # ✅ FORMATLI TEXT (Rasm 1)
    help_text = """<b>🤖 Botimizning buyruqlari!</b>

/mymembers - 📊 <i>Siz qo'shgan odamlar soni!</i>
__________________________
/yourmembers - 📈 <i>Reply qilingan odamning, guruhga qo'shgan odamlar soni!</i>
__________________________
/top - 🏆 <i>Eng ko'p odam qo'shgan 10 talik!</i>
__________________________
/delson - 🗑 <i>Guruhga odam qo'shganlarni barchasini tozalash!</i>
__________________________
/clean - 🧹 <i>Reply qilingan habar egasini malumotlarini 0 ga tenglash!</i>

<b>👥 Guruhga odam yigʻish buyruqlari</b>

/add - <i>buyrug'i Guruhingizga majburiy odam qo'shishni yoqadi!. Bu orqali Guruhingizga istagancha odam yigʻib olasiz.</i>
__________________________
/add 10 - <i>majburiy odam qo'shishni yoqish!</i>
❗️ eslatma: <i>10 soni o'rniga istagan raqamizni yozib jonatishiz mumkin!</i>
__________________________
/add off - <i>majburiy odam qo'shishni o'chirib qoyish uchun!</i>

/textforce - <i>majburiy odam qo'sish matnini tagiga matn qo'shish</i>
Na'muna: <code>/textforce Salom dunyo!</code>

/textforce 0 - <i>majburiy odam qo'shish matnini o'chirib qo'yish!</i>

/text_time - <i>majburiy odam qo'shish matni avtomatik o'chish vaqti!</i>

/deforce (id yoki reply) - <i>majburiy odam qo'shish ma'lumotini tozalash!</i>

/plus (id yoki reply) - <i>o'zingizni balingizni boshqa foydalanuvchiga o'tkazish.</i>

/priv (id yoki reply) - <i>guruhingizni oddiy odamlariga imtiyoz berish.</i>
__________________________

<b>Bot orqali kanal va guruh o'rtasida majburiy azolik tizimini sozlash mumkin</b>

/set - <i>Majburiy a'zolik tizimini sozlash.</i>
🔖 Na'muna: <code>/set @FoydaliBotIar_TG</code>

/unlink - <i>Sozlangan kanallarni o'chirib tashlash.</i>"""

    await message.answer(
        help_text,
        parse_mode="HTML",
        reply_markup=keyboard
    )
