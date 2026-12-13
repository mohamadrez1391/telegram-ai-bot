"""TTS command handler."""
import asyncio
import logging
from pathlib import Path
from telegram import Update
from telegram.ext import ContextTypes

from bot.utils.database import get_or_create_user
from apps.tts.models import TTSVoice, TTSRequest

logger = logging.getLogger('bot.tts')


async def handle_tts(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text if update.message else ''

    if text == '🔊 Text to Speech':
        await update.message.reply_text(
            "🔊 **Text to Speech**\n\n"
            "Send me any text and I'll convert it to speech.\n"
            "Supported languages: English, Persian, Arabic, Spanish, French, German, Japanese, Korean, Turkish",
            parse_mode='Markdown',
        )
        context.user_data['awaiting_tts'] = True
        return

    if context.user_data.get('awaiting_tts'):
        context.user_data['awaiting_tts'] = False

        user = get_or_create_user({
            'id': update.effective_user.id,
            'username': update.effective_user.username or '',
            'first_name': update.effective_user.first_name or '',
        })

        if not user.can_make_request():
            await update.message.reply_text("⚠️ Daily request limit reached.")
            return

        await update.message.reply_text("🔊 Generating audio...")

        try:
            import edge_tts
            voice = user.preferred_language or 'en'
            voice_map = {
                'en': 'en-US-AriaNeural',
                'fa': 'fa-IR-DilaraNeural',
                'es': 'es-ES-ElviraNeural',
                'fr': 'fr-FR-DeniseNeural',
                'de': 'de-DE-KatjaNeural',
                'ja': 'ja-JP-NanamiNeural',
                'ko': 'ko-KR-SunHiNeural',
                'tr': 'tr-TR-EmelNeural',
            }
            voice_name = voice_map.get(voice, 'en-US-AriaNeural')

            output_dir = Path('media/tts') / str(user.id)
            output_dir.mkdir(parents=True, exist_ok=True)
            output_file = str(output_dir / f'{update.message.message_id}.mp3')

            async def _gen():
                communicate = edge_tts.Communicate(text, voice_name)
                await communicate.save(output_file)

            await _gen()

            with open(output_file, 'rb') as audio:
                await update.message.reply_audio(audio=audio, caption="🔊 TTS Audio")
            user.use_credit(1)

        except Exception as e:
            logger.error(f'TTS error: {e}')
            await update.message.reply_text(f"❌ TTS failed: {str(e)}")
