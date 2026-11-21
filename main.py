import os
import asyncio
from flask import Flask, request, jsonify, abort
from aiogram import Bot, Dispatcher
from aiogram.types import Update

from config import settings
from database import db
from handlers import router

bot = Bot(token=settings.BOT_TOKEN)
dp = Dispatcher()
dp.include_router(router)

app = Flask(__name__)

# Initialize DB and webhook on first request
_initialized = False

async def _init():
    global _initialized
    if _initialized:
        return
    await db.init_db()
    webhook_url = settings.webhook_url
    await bot.set_webhook(
        url=webhook_url,
        secret_token=settings.WEBHOOK_SECRET,
        drop_pending_updates=True
    )
    print(f"✅ Webhook successfully set to: {webhook_url}")
    _initialized = True

@app.route("/")
def health_check():
    return jsonify({"status": "ok", "service": "Anonymous Chat Telegram Bot"})

@app.route(settings.WEBHOOK_PATH, methods=["POST"])
def bot_webhook():
    # Verify secret token for security
    secret = request.headers.get("X-Telegram-Bot-Api-Secret-Token")
    if secret != settings.WEBHOOK_SECRET:
        abort(401)

    # Run async init + processing in event loop
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        loop.run_until_complete(_init())
        update_data = request.get_json(force=True)
        update = Update.model_validate(update_data, context={"bot": bot})
        loop.run_until_complete(dp.feed_webhook_update(bot, update))
    finally:
        loop.close()

    return jsonify({"status": "ok"})

# WSGI entry point for cPanel Passenger
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", 8080)))