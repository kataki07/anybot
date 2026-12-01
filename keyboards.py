from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)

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

def target_gender_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="👨 پسر", callback_data="target_gender:male"),
                InlineKeyboardButton(text="👩 دختر", callback_data="target_gender:female"),
            ],
            [InlineKeyboardButton(text="🎲 فرقی نمی‌کند", callback_data="target_gender:any")],
            [InlineKeyboardButton(text="🔙 بازگشت", callback_data="target_gender:back")],
        ]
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
