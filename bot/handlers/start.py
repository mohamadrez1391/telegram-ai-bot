"""Start command handler."""
from telegram import Update
from telegram.ext import ContextTypes

from bot.keyboards.inline import main_menu_keyboard
from bot.utils.database import get_or_create_user


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_data = update.effective_user
    telegram_data = {
        'id': user_data.id,
        'username': user_data.username or '',
        'first_name': user_data.first_name or '',
        'last_name': user_data.last_name or '',
    }
    user = get_or_create_user(telegram_data)

    welcome = (
        f"Welcome, {user_data.first_name}! 👋\n\n"
        f"I'm your AI-powered Telegram bot with many features:\n\n"
        f"💬 **Chat with AI** - Talk to various AI models\n"
        f"📝 **Novel Writer** - Write novels with AI\n"
        f"📥 **Downloader** - Download from YouTube, Instagram, TikTok, etc.\n"
        f"🎨 **Image Generation** - Create images with AI\n"
        f"🔊 **Text to Speech** - Convert text to audio\n"
        f"🎤 **Speech to Text** - Transcribe audio\n"
        f"🌐 **Translation** - Translate between 100+ languages\n"
        f"📋 **OCR** - Extract text from images\n"
        f"📄 **PDF Tools** - Create, extract, summarize PDFs\n\n"
        f"💰 You have **{user.credits}** credits.\n"
        f"Choose a feature from the menu below:"
    )

    await update.message.reply_text(
        welcome, reply_markup=main_menu_keyboard(), parse_mode='Markdown',
    )
