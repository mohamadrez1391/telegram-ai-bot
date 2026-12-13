"""OCR handler."""
import logging
from pathlib import Path
from telegram import Update
from telegram.ext import ContextTypes

from bot.utils.database import get_or_create_user

logger = logging.getLogger('bot.ocr')


async def handle_ocr(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text if update.message else ''
    if text != '📋 OCR':
        return

    context.user_data['awaiting_ocr'] = True
    await update.message.reply_text(
        "📋 **OCR - Text Extraction**\n\n"
        "Send me an image and I'll extract text from it.\n"
        "Supports: English, Persian, Arabic, and more.\n\n"
        "I'll detect the language automatically.",
        parse_mode='Markdown',
    )


async def handle_ocr_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.user_data.get('awaiting_ocr') and not update.message.caption:
        return

    if update.message.photo:
        user = get_or_create_user({
            'id': update.effective_user.id,
            'username': update.effective_user.username or '',
            'first_name': update.effective_user.first_name or '',
        })

        if not user.can_make_request():
            await update.message.reply_text("⚠️ Daily request limit reached.")
            return

        await update.message.reply_text("📋 Extracting text...")

        try:
            photo = update.message.photo[-1]
            file = await photo.get_file()
            img_path = f"media/ocr/{user.id}_{update.message.message_id}.jpg"
            await file.download_to_drive(img_path)

            import pytesseract
            from PIL import Image

            img = Image.open(img_path)

            # Try Persian first, then English
            try:
                text = pytesseract.image_to_string(img, lang='fas+eng')
            except Exception:
                text = pytesseract.image_to_string(img, lang='eng')

            if text.strip():
                await update.message.reply_text(
                    f"📋 **Extracted Text:**\n\n{text[:4000]}",
                    parse_mode='Markdown',
                )
            else:
                await update.message.reply_text("📋 No text found in the image.")
            user.use_credit(1)

        except Exception as e:
            logger.error(f'OCR error: {e}')
            await update.message.reply_text(f"❌ OCR failed: {str(e)}")
