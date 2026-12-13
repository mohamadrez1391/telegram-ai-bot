"""Telegram AI Bot - Main Entry Point"""
import asyncio
import logging
import os
import sys

from telegram.ext import ApplicationBuilder

# Add backend to path for Django imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django
django.setup()

from config import settings
from bot.handlers import (
    start, help_cmd, settings_cmd, model_select,
    chat, novel, downloader, image_gen,
    tts_cmd, stt_cmd, translate_cmd, ocr_cmd, pdf_cmd,
)
from bot.middlewares.user_middleware import UserMiddleware
from bot.middlewares.activity_middleware import ActivityMiddleware
from bot.utils.database import init_db

logger = logging.getLogger('bot')


def main():
    init_db()

    app = ApplicationBuilder().token(settings.TELEGRAM_BOT_TOKEN).build()

    # Middlewares
    app.add_handler(UserMiddleware())
    app.add_handler(ActivityMiddleware())

    # Command handlers
    app.add_handler(start.handler)
    app.add_handler(help_cmd.handler)
    app.add_handler(settings_cmd.handler)
    app.add_handler(model_select.handler)

    # Feature handlers
    app.add_handler(chat.handler)
    app.add_handler(novel.handler)
    app.add_handler(downloader.handler)
    app.add_handler(image_gen.handler)
    app.add_handler(tts_cmd.handler)
    app.add_handler(stt_cmd.handler)
    app.add_handler(translate_cmd.handler)
    app.add_handler(ocr_cmd.handler)
    app.add_handler(pdf_cmd.handler)

    logger.info("Bot started successfully!")
    app.run_polling(drop_pending_updates=True)


if __name__ == '__main__':
    logging.basicConfig(
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        level=logging.INFO,
    )
    main()
