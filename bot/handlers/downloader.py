"""Downloader handler."""
import re
import logging
from telegram import Update
from telegram.ext import ContextTypes

from bot.utils.database import get_or_create_user
from apps.downloader.models import DownloadTask
from apps.downloader.tasks import process_download, detect_source

logger = logging.getLogger('bot.downloader')


async def handle_downloader(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text if update.message else ''

    if text != '📥 Downloader':
        # Check if it's a URL
        url_pattern = r'https?://[^\s]+'
        if re.match(url_pattern, text):
            await handle_download_url(update, context, text)
            return
        return

    await update.message.reply_text(
        "📥 **Downloader**\n\n"
        "Send me a URL to download:\n"
        "• YouTube videos/audio\n"
        "• Instagram posts/stories\n"
        "• TikTok videos\n"
        "• Facebook videos\n"
        "• Pinterest images\n"
        "• X/Twitter media\n\n"
        "Just paste the link!",
        parse_mode='Markdown',
    )


async def handle_download_url(update: Update, context: ContextTypes.DEFAULT_TYPE, url: str):
    user = get_or_create_user({
        'id': update.effective_user.id,
        'username': update.effective_user.username or '',
        'first_name': update.effective_user.first_name or '',
    })

    if not user.can_make_request():
        await update.message.reply_text("⚠️ Daily request limit reached.")
        return

    source = detect_source(url)

    task = DownloadTask.objects.create(
        user=user, url=url, source=source, media_type='video',
        quality='best', status='processing',
    )

    await update.message.reply_text(
        f"📥 Starting download...\n"
        f"📱 Source: {source.title()}\n"
        f"⏳ Processing...",
    )

    try:
        process_download(task.id)

        task.refresh_from_db()
        if task.status == 'completed':
            await update.message.reply_text(
                f"✅ **Download Complete!**\n\n"
                f"📱 Source: {source.title()}\n"
                f"📄 Title: {task.title}\n"
                f"📊 Size: {task.file_size / 1024 / 1024:.1f} MB" if task.file_size else "",
                parse_mode='Markdown',
            )
        else:
            await update.message.reply_text(
                f"❌ Download failed: {task.error_message}",
            )

    except Exception as e:
        logger.error(f'Download error: {e}')
        await update.message.reply_text(f"❌ Download error: {str(e)}")
