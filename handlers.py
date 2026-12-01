from aiogram import Router, F, Bot
from aiogram.filters import CommandStart, Command
from aiogram.filters.command import CommandObject
from aiogram.exceptions import TelegramForbiddenError
from aiogram.types import CallbackQuery, Message
from database import db
from keyboards import (
    chatting_keyboard,
    gender_keyboard,
    main_keyboard,
    searching_keyboard,
    target_gender_keyboard,
)

router = Router()

@router.message(CommandStart(deep_link=True))
async def start_from_anonymous_link(message: Message, command: CommandObject, bot: Bot):
    payload = command.args
    if (
        not payload
        or len(payload) > 64
        or not payload.isascii()
        or not all(char.isalnum() or char in "_-" for char in payload)
    ):
        await message.answer("لینک ناشناس معتبر نیست.", reply_markup=main_keyboard())
        return

    partner_id = await db.get_link_owner(payload)
    user_id = message.from_user.id
    if partner_id is None:
        await message.answer("این لینک ناشناس معتبر نیست یا دیگر فعال نیست.", reply_markup=main_keyboard())
        return
    if partner_id == user_id:
        await message.answer("این لینک برای شروع چت معتبر نیست.", reply_markup=main_keyboard())
        return

    connected = await db.connect_direct_users(user_id, partner_id)
    if not connected:
        await message.answer(
            "امکان اتصال نیست؛ شما یا صاحب لینک در حال حاضر در یک چت فعال هستید.",
            reply_markup=main_keyboard(),
        )
        return

    match_msg = "🎉 از طریق لینک ناشناس به شما وصل شدند. اکنون می‌توانید پیام ارسال کنید."
    try:
        await bot.send_message(partner_id, match_msg, reply_markup=chatting_keyboard())
    except TelegramForbiddenError:
        await db.end_chat(user_id)
        await message.answer(
            "صاحب لینک در دسترس نیست. لطفاً بعداً دوباره تلاش کنید.",
            reply_markup=main_keyboard(),
        )
        return

    await message.answer(
        "🎉 به صاحب لینک وصل شدید. اکنون می‌توانید پیام ارسال کنید.",
        reply_markup=chatting_keyboard(),
    )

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

@router.message(F.text == "👤 جنسیت من")
async def set_gender_prompt(message: Message):
    await message.answer("لطفاً جنسیت خود را انتخاب کنید:", reply_markup=gender_keyboard())

@router.message(F.text == "🔗 لینک ناشناس من")
async def anonymous_link_handler(message: Message, bot: Bot):
    bot_info = await bot.get_me()
    if not bot_info.username:
        await message.answer("ساخت لینک ممکن نیست؛ نام کاربری بات تنظیم نشده است.")
        return

    token = await db.get_or_create_link_token(message.from_user.id)
    link = f"https://t.me/{bot_info.username}?start={token}"
    await message.answer(f"🔗 لینک چت ناشناس شما:\n{link}")

@router.message(F.text.in_({"👨 پسر", "👩 دختر"}))
async def set_gender_handler(message: Message):
    gender = "male" if message.text == "👨 پسر" else "female"
    await db.set_gender(message.from_user.id, gender)
    await message.answer("جنسیت شما ثبت شد.", reply_markup=main_keyboard())

@router.message(F.text == "🔙 بازگشت به منوی اصلی")
async def back_to_main_menu(message: Message):
    await message.answer("به منوی اصلی برگشتید.", reply_markup=main_keyboard())

@router.message(F.text == "🎯 هم‌صحبت دلخواه")
async def set_target_gender_prompt(message: Message):
    await message.answer(
        "جنسیت هم‌صحبت دلخواهتان را انتخاب کنید:",
        reply_markup=target_gender_keyboard(),
    )

@router.callback_query(F.data.startswith("target_gender:"))
async def set_target_gender_handler(callback: CallbackQuery):
    if callback.data is None:
        await callback.answer("دکمه نامعتبر است.", show_alert=True)
        return

    choice = callback.data.removeprefix("target_gender:")
    if choice == "back":
        await callback.answer()
        if isinstance(callback.message, Message):
            await callback.message.answer("به منوی اصلی برگشتید.", reply_markup=main_keyboard())
        return

    gender_labels = {"male": "پسر", "female": "دختر", "any": "فرقی نمی‌کند"}
    if choice not in gender_labels:
        await callback.answer("گزینه معتبر نیست.", show_alert=True)
        return

    await db.set_target_gender(callback.from_user.id, choice)
    await callback.answer("ترجیح شما ثبت شد.")
    if isinstance(callback.message, Message):
        await callback.message.answer(
            f"ترجیح هم‌صحبت شما ثبت شد: {gender_labels[choice]}",
            reply_markup=main_keyboard(),
        )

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
