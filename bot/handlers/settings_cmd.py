"""Settings command handler."""
from telegram import Update
from telegram.ext import ContextTypes

from bot.keyboards.inline import settings_keyboard
from bot.utils.database import get_or_create_user


async def settings_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = get_or_create_user({
        'id': update.effective_user.id,
        'username': update.effective_user.username or '',
        'first_name': update.effective_user.first_name or '',
    })

    text = (
        f"⚙️ **Settings**\n\n"
        f"🤖 Current Model: **{user.preferred_ai_model}**\n"
        f"💬 System Prompt: **{user.system_prompt[:50] or 'Default'}**\n"
        f"🌐 Language: **{user.preferred_language}**\n"
        f"💰 Credits: **{user.credits}**\n"
        f"📅 Subscription: **{'Active' if user.is_subscribed else 'Free'}**\n"
    )

    await update.message.reply_text(text, reply_markup=settings_keyboard(), parse_mode='Markdown')
