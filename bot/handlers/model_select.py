"""Model selection handler."""
from telegram import Update
from telegram.ext import ContextTypes

from bot.keyboards.inline import ai_provider_keyboard, ai_model_keyboard
from bot.utils.database import get_or_create_user


async def model_select(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == 'back_main':
        from bot.handlers.start import start
        await query.message.delete()
        await start(update, context)
        return

    if query.data == 'ai_providers':
        await query.edit_message_text(
            "🤖 Choose an AI Provider:", reply_markup=ai_provider_keyboard(),
        )
        return

    if query.data.startswith('ai_provider:'):
        provider = query.data.split(':')[1]
        await query.edit_message_text(
            f"🤖 Choose a model from {provider.title()}:",
            reply_markup=ai_model_keyboard(provider),
        )
        return

    if query.data.startswith('ai_model:'):
        parts = query.data.split(':')
        provider_slug = parts[1]
        model_id = ':'.join(parts[2:])
        user = get_or_create_user({
            'id': query.from_user.id,
            'username': query.from_user.username or '',
            'first_name': query.from_user.first_name or '',
        })
        user.preferred_ai_model = model_id
        user.save(update_fields=['preferred_ai_model'])
        await query.edit_message_text(
            f"✅ Model changed to **{model_id}**",
            parse_mode='Markdown',
        )
        return

    if query.data == 'set_system_prompt':
        context.user_data['awaiting_system_prompt'] = True
        await query.edit_message_text(
            "📝 Send me your new system prompt.\n"
            "This will be used for all conversations.\n"
            "Send /cancel to cancel."
        )
        return

    if query.data == 'set_language':
        from bot.keyboards.inline import translation_language_keyboard
        await query.edit_message_text(
            "🌐 Choose your preferred language:",
            reply_markup=translation_language_keyboard(),
        )
        return

    if query.data.startswith('translate_lang:'):
        lang = query.data.split(':')[1]
        user = get_or_create_user({
            'id': query.from_user.id,
            'username': query.from_user.username or '',
            'first_name': query.from_user.first_name or '',
        })
        user.preferred_language = lang
        user.save(update_fields=['preferred_language'])
        await query.edit_message_text(f"✅ Language set to **{lang}**", parse_mode='Markdown')
        return

    if query.data == 'show_credits':
        user = get_or_create_user({
            'id': query.from_user.id,
            'username': query.from_user.username or '',
            'first_name': query.from_user.first_name or '',
        })
        text = (
            f"💰 **Credits**\n\n"
            f"Balance: **{user.credits}** credits\n"
            f"Daily requests: **{user.daily_requests}/{user.daily_requests_limit}**\n"
            f"Subscription: **{'Active' if user.is_subscribed else 'Free'}**"
        )
        await query.edit_message_text(text, parse_mode='Markdown')
        return
