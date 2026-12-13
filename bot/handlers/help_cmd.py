"""Help command handler."""
from telegram import Update
from telegram.ext import ContextTypes


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    help_text = (
        "📚 **Help Guide**\n\n"
        "🤖 **AI Chat**\n"
        "Send any text message to chat with AI. You can:\n"
        "• Choose different AI models\n"
        "• Set a custom system prompt\n"
        "• Send images for vision models\n\n"
        "📝 **Novel Writer**\n"
        "• Create novels with AI assistance\n"
        "• Generate chapters automatically\n"
        "• Export to PDF/DOCX\n\n"
        "📥 **Downloader**\n"
        "• Paste a URL to download\n"
        "• Supports YouTube, Instagram, TikTok, etc.\n\n"
        "🎨 **Image Generation**\n"
        "• Describe the image you want\n"
        "• Choose from DALL-E, Stable Diffusion\n\n"
        "🔊 **TTS / 🎤 STT**\n"
        "• Convert text to speech (multiple voices)\n"
        "• Transcribe audio files\n\n"
        "🌐 **Translation**\n"
        "• Auto-detect language\n"
        "• 100+ languages supported\n\n"
        "📋 **OCR**\n"
        "• Extract text from images\n"
        "• Supports Persian & English\n\n"
        "📄 **PDF Tools**\n"
        "• Text to PDF, extract text, AI summarize\n\n"
        "💳 **Credits**\n"
        "• Free users get daily credits\n"
        "• Purchase more or subscribe\n\n"
        "Use /start to return to main menu."
    )
    await update.message.reply_text(help_text, parse_mode='Markdown')
