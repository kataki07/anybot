# 🤖 Anonymous Chat Telegram Webhook Bot (معماری و راهنمای نصب)

یک ربات تلگرام چت ناشناس مدرن و آسنکرون که با **Python 3.11+**, **aiogram 3**, **FastAPI** و **SQLite** پیاده‌سازی شده است.

---

## 🏗️ ویژگی‌ها و معماری پروژه

1. **ارتباط بر پایه Webhook**: پردازش سریع درخواست‌ها با استفاده از `FastAPI` و `Uvicorn` به جای Long Polling.
2. **پایگاه داده SQLite با WAL Mode**: مدیریت همزمانی و تراکنش‌های `BEGIN IMMEDIATE` برای جلوگیری از Race Condition هنگام اتصال دو کاربر همزمان.
3. **حفظ ناشناسی کامل**: استفاده از `bot.copy_message` جهت ارسال تمام انواع پیام‌ها (متن، عکس، ویس، استیکر، ویدیو و ...) بدون لوشدن هویت فرستنده.
4. **امنیت Webhook**: احراز هویت درخواست‌های ورودی تلگرام با Secret Token اختصاصی (`X-Telegram-Bot-Api-Secret-Token`).

---

## 📂 ساختار فایل‌ها

```
anonymous_chat_bot/
├── config.py         # تنظیمات پروژه و متغیرهای محیطی
├── database.py       # لایه پایگاه داده SQLite و منطق صف/اتصال کاربران
├── handlers.py       # منطق دستورات و مدیریت چت و بازارسال پیام‌ها
├── keyboards.py      # منوها و کیبوردهای ربات
├── main.py           # نقطه شروع برنامه و Webhook سرور FastAPI
└── requirements.txt  # نیازمندی‌های پروژه
```

---

## 🚀 راهنمای راه‌اندازی و اجرا

### ۱. نصب نیازمندی‌ها
پکیج‌های مورد نیاز را نصب کنید:
```bash
pip install -r requirements.txt
```

### ۲. تنظیم متغیرهای محیطی
متغیرهای لازم را در محیط یا فایل `.env` تعریف کنید:
```bash
export BOT_TOKEN="123456789:ABCdefGHIjklMNOpqrsTUVwxyZ"
export WEBHOOK_HOST="https://your-domain.com"
export WEBHOOK_PATH="/webhook"
export WEBHOOK_SECRET="super-secret-key"
export PORT=8080
export DB_PATH="anonymous_chat.db"
```

### ۳. اجرای برنامه
سرور FastAPI را اجرا کنید:
```bash
python main.py
```
یا با Uvicorn مستقیم:
```bash
uvicorn main:app --host 0.0.0.0 --port 8080
```

---

## 📊 ساختار جدول SQLite

جدول `users` برای ذخیره وضعیت کاربران:

| ستون | نوع داده | توضیحات |
| :--- | :--- | :--- |
| `user_id` | `INTEGER PRIMARY KEY` | شناسه عددی کاربر در تلگرام |
| `status` | `TEXT` | وضعیت کاربر (`idle`, `searching`, `chatting`) |
| `partner_id` | `INTEGER` | شناسه کاربر متصل شده (در صورت چت فعال) |
| `created_at` | `TIMESTAMP` | زمان ثبت نام اولیه |
