"""STT command handler."""
import logging
from telegram import Update
from telegram.ext import ContextTypes

from bot.utils.database import get_or_create_user

logger = logging.getLogger('bot.stt')


async def handle_stt(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text if update.message else ''
    if text != '🎤 Speech to Text':
        return

    await update.message.reply_text(
        "🎤 **Speech to Text**\n\n"
        "Send me a voice message or audio file\n"
        "and I'll transcribe it to text.\n\n"
        "Supported formats: MP3, WAV, M4A, OGG",
        parse_mode='Markdown',
    )


async def handle_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.voice and not update.message.audio:
        return

    user = get_or_create_user({
        'id': update.effective_user.id,
        'username': update.effective_user.username or '',
        'first_name': update.effective_user.first_name or '',
    })

    if not user.can_make_request():
        await update.message.reply_text("⚠️ Daily request limit reached.")
        return

    await update.message.reply_text("🎤 Transcribing audio...")

    try:
        audio_file = update.message.voice or update.message.audio
        file = await audio_file.get_file()
        audio_path = f"media/stt/{user.id}_{update.message.message_id}.ogg"
        await file.download_to_drive(audio_path)

        import openai
        client = openai.AsyncOpenAI()
        with open(audio_path, 'rb') as audio:
            response = await client.audio.transcriptions.create(
                model="whisper-1", file=audio,
            )

        text = response.text
        await update.message.reply_text(
            f"🎤 **Transcription:**\n\n{text}",
            parse_mode='Markdown',
        )
        user.use_credit(1)

    except Exception as e:
        logger.error(f'STT error: {e}')
        await update.message.reply_text(f"❌ Transcription failed: {str(e)}")
