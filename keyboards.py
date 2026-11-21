from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def main_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🔍 شروع چت ناشناس")],
            [KeyboardButton(text="👤 جنسیت من"), KeyboardButton(text="🎯 هم‌صحبت دلخواه")],
            [KeyboardButton(text="🔗 لینک ناشناس من"), KeyboardButton(text="ℹ️ راهنما")]
        ],
        resize_keyboard=True
    )

def gender_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="👨 پسر"), KeyboardButton(text="👩 دختر")],
            [KeyboardButton(text="🔙 بازگشت به منوی اصلی")]
        ],
        resize_keyboard=True
    )

def target_gender_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="👨 پسر"), KeyboardButton(text="👩 دختر")],
            [KeyboardButton(text="🎲 فرقی نمیکنه")],
            [KeyboardButton(text="🔙 بازگشت به منوی اصلی")]
        ],
        resize_keyboard=True
    )

def searching_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="❌ لغو جستجو")]
        ],
        resize_keyboard=True
    )

def chatting_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="⏭️ نفر بعدی"), KeyboardButton(text="❌ پایان چت")]
        ],
        resize_keyboard=True
    )
