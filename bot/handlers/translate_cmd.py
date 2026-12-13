"""Translation handler."""
import logging
from telegram import Update
from telegram.ext import ContextTypes

from bot.utils.database import get_or_create_user
from bot.config import TRANSLATION_LANGUAGES

logger = logging.getLogger('bot.translate')


async def handle_translate(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text if update.message else ''

    if text == '🌐 Translation':
        context.user_data['awaiting_translate'] = True
        await update.message.reply_text(
            "🌐 **Translation**\n\n"
            "Send me text to translate.\n"
            f"Current target: **{context.user_data.get('translate_target', 'fa')}**\n\n"
            "Use /target LANG to change target language.\n"
            "Supported: " + ", ".join(TRANSLATION_LANGUAGES.keys()),
            parse_mode='Markdown',
        )
        return

    if context.user_data.get('awaiting_translate'):
        context.user_data['awaiting_translate'] = False

        user = get_or_create_user({
            'id': update.effective_user.id,
            'username': update.effective_user.username or '',
            'first_name': update.effective_user.first_name or '',
        })

        if not user.can_make_request():
            await update.message.reply_text("⚠️ Daily request limit reached.")
            return

        target = context.user_data.get('translate_target', 'fa')

        try:
            from deep_translator import GoogleTranslator
            detected = GoogleTranslator(source='auto', target='en').translate(text[:500])
            translated = GoogleTranslator(source='auto', target=target).translate(text)

            await update.message.reply_text(
                f"🌐 **Translation** ({target}):\n\n{translated}",
                parse_mode='Markdown',
            )
            user.use_credit(1)

        except Exception as e:
            logger.error(f'Translation error: {e}')
            await update.message.reply_text(f"❌ Translation failed: {str(e)}")
