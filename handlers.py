from aiogram import Router, F, Bot
from aiogram.filters import CommandStart, Command
from aiogram.types import Message
from database import db
from keyboards import main_keyboard, searching_keyboard, chatting_keyboard

router = Router()

@router.message(CommandStart())
@router.message(F.text == "ℹ️ راهنما")
async def cmd_start(message: Message):
    welcome_text = (
        "👋 **به ربات چت ناشناس خوش آمدید!**\n\n"
        "با استفاده از این ربات می‌توانید به‌صورت کاملاً ناشناس با کاربران دیگر گفتگو کنید.\n\n"
        "دستورات و دکمه‌ها:\n"
        "▫️ `🔍 شروع چت ناشناس` - پیدا کردن هم‌صحبت جدید\n"
        "▫️ `❌ پایان چت` - قطع ارتباط فعلی\n"
        "▫️ `⏭️ نفر بعدی` - قطع چت فعلی و جستجوی هم‌صحبت جدید"
    )
    await message.answer(welcome_text, reply_markup=main_keyboard(), parse_mode="Markdown")

@router.message(F.text == "🔍 شروع چت ناشناس")
@router.message(Command("search"))
async def start_chat(message: Message, bot: Bot):
    user_id = message.from_user.id
    status, partner_id = await db.get_user_status(user_id)

    if status == "chatting":
        await message.answer("شما در حال حاضر در یک چت فعال هستید!", reply_markup=chatting_keyboard())
        return

    if status == "searching":
        await message.answer("در حال جستجوی هم‌صحبت... لطفاً شکیبا باشید.", reply_markup=searching_keyboard())
        return

    partner_id = await db.start_search(user_id)

    if partner_id:
        match_msg = "🎉 **هم‌صحبت پیدا شد!**\nاکنون می‌توانید پیام ارسال کنید."
        await message.answer(match_msg, reply_markup=chatting_keyboard(), parse_mode="Markdown")
        try:
            await bot.send_message(partner_id, match_msg, reply_markup=chatting_keyboard(), parse_mode="Markdown")
        except Exception:
            # If sending fails (e.g., partner blocked bot), end session
            await db.end_chat(user_id)
            await message.answer("مشکلی در برقراری ارتباط رخ داد. دوباره تلاش کنید.", reply_markup=main_keyboard())
    else:
        await message.answer("🔎 در حال جستجوی هم‌صحبت... به محض پیدا شدن کاربر متصل می‌شوید.", reply_markup=searching_keyboard())

@router.message(F.text == "❌ لغو جستجو")
async def cancel_search_handler(message: Message):
    user_id = message.from_user.id
    cancelled = await db.cancel_search(user_id)
    if cancelled:
        await message.answer("جستجو لغو شد.", reply_markup=main_keyboard())
    else:
        await message.answer("شما در حالت جستجو نبودید.", reply_markup=main_keyboard())

@router.message(F.text == "❌ پایان چت")
@router.message(Command("stop"))
async def stop_chat_handler(message: Message, bot: Bot):
    user_id = message.from_user.id
    partner_id = await db.end_chat(user_id)

    if partner_id:
        await message.answer("چت پایان یافت.", reply_markup=main_keyboard())
        try:
            await bot.send_message(partner_id, "طرف مقابل چت را پایان داد.", reply_markup=main_keyboard())
        except Exception:
            pass
    else:
        await message.answer("شما در چت فعالی نیستید.", reply_markup=main_keyboard())

@router.message(F.text == "⏭️ نفر بعدی")
@router.message(Command("next"))
async def next_partner_handler(message: Message, bot: Bot):
    user_id = message.from_user.id
    
    # End current chat if active
    partner_id = await db.end_chat(user_id)
    if partner_id:
        try:
            await bot.send_message(partner_id, "طرف مقابل چت را پایان داد.", reply_markup=main_keyboard())
        except Exception:
            pass

    # Start new search immediately
    new_partner_id = await db.start_search(user_id)
    if new_partner_id:
        match_msg = "🎉 **هم‌صحبت جدید پیدا شد!**\nاکنون می‌توانید پیام ارسال کنید."
        await message.answer(match_msg, reply_markup=chatting_keyboard(), parse_mode="Markdown")
        try:
            await bot.send_message(new_partner_id, match_msg, reply_markup=chatting_keyboard(), parse_mode="Markdown")
        except Exception:
            await db.end_chat(user_id)
            await message.answer("مشکلی در برقراری ارتباط رخ داد. دوباره تلاش کنید.", reply_markup=main_keyboard())
    else:
        await message.answer("🔎 در حال جستجوی هم‌صحبت جدید...", reply_markup=searching_keyboard())

@router.message()
async def relay_message_handler(message: Message, bot: Bot):
    user_id = message.from_user.id
    status, partner_id = await db.get_user_status(user_id)

    if status == "chatting" and partner_id:
        try:
            # Copy message preserves media, text, captions, audio, stickers, etc. anonymously
            await bot.copy_message(
                chat_id=partner_id,
                from_chat_id=user_id,
                message_id=message.message_id
            )
        except Exception:
            # Handle case where partner blocked bot or disconnected unexpectedly
            await db.end_chat(user_id)
            await message.answer("ارسال پیام ناموفق بود. هم‌صحبت شما چت را ترک کرده است.", reply_markup=main_keyboard())
    else:
        await message.answer("شما متصل به هم‌صحبتی نیستید! برای شروع روی `🔍 شروع چت ناشناس` کلیک کنید.", reply_markup=main_keyboard())
