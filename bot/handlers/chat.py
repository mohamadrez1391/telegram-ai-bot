"""AI Chat handler."""
import asyncio
import logging
from telegram import Update, InputFile
from telegram.ext import ContextTypes, MessageHandler, filters

from bot.utils.database import get_or_create_user, get_or_create_conversation
from apps.ai_chat.services import get_provider_service, OpenAIService
from apps.ai_chat.models import AIModel, Conversation, ChatMessage

logger = logging.getLogger('bot.chat')


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return

    text = update.message.text

    # Handle system prompt setting
    if context.user_data.get('awaiting_system_prompt'):
        context.user_data['awaiting_system_prompt'] = False
        user = get_or_create_user({
            'id': update.effective_user.id,
            'username': update.effective_user.username or '',
            'first_name': update.effective_user.first_name or '',
        })
        user.system_prompt = text
        user.save(update_fields=['system_prompt'])
        await update.message.reply_text("✅ System prompt updated!")
        return

    # Skip command-like messages
    if text.startswith('/') or text in [
        '💬 Chat with AI', '📝 Novel Writer', '📥 Downloader',
        '🎨 Image Generation', '🔊 Text to Speech', '🎤 Speech to Text',
        '🌐 Translation', '📋 OCR', '📄 PDF Tools', '⚙️ Settings',
    ]:
        return

    user = get_or_create_user({
        'id': update.effective_user.id,
        'username': update.effective_user.username or '',
        'first_name': update.effective_user.first_name or '',
    })

    if not user.can_make_request():
        await update.message.reply_text(
            "⚠️ Daily request limit reached. Please subscribe or wait until tomorrow."
        )
        return

    await update.message.reply_text("🤔 Thinking...")

    conversation_id = context.user_data.get('conversation_id')
    conversation = get_or_create_conversation(user, conversation_id)
    context.user_data['conversation_id'] = conversation.id

    system_prompt = user.system_prompt or "You are a helpful AI assistant. Be concise and helpful."
    messages = [{'role': 'system', 'content': system_prompt}]

    prev_messages = list(
        conversation.messages.order_by('created_at').values('role', 'content')[-20:]
    )
    messages.extend(prev_messages)
    messages.append({'role': 'user', 'content': text})

    ChatMessage.objects.create(conversation=conversation, role='user', content=text)

    try:
        model_id = user.preferred_ai_model or 'gpt-4o-mini'
        model = AIModel.objects.filter(model_id=model_id, is_active=True).first()
        if not model:
            model = AIModel.objects.filter(is_active=True).first()

        provider_slug = model.provider.slug
        service = get_provider_service(provider_slug)

        result = await service.send_message(
            messages=messages,
            model=model.model_id,
            max_tokens=model.max_output_tokens,
        )

        response_text = result['content']
        ChatMessage.objects.create(
            conversation=conversation, role='assistant', content=response_text,
            model_used=model.model_id,
        )
        user.use_credit(1)

        if len(response_text) > 4000:
            parts = [response_text[i:i+4000] for i in range(0, len(response_text), 4000)]
            for part in parts:
                await update.message.reply_text(part, parse_mode='Markdown')
        else:
            await update.message.reply_text(response_text, parse_mode='Markdown')

    except Exception as e:
        logger.error(f'Chat error: {e}')
        await update.message.reply_text(f"❌ Error: {str(e)}")


async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.photo:
        return

    user = get_or_create_user({
        'id': update.effective_user.id,
        'username': update.effective_user.username or '',
        'first_name': update.effective_user.first_name or '',
    })

    if not user.can_make_request():
        await update.message.reply_text("⚠️ Daily request limit reached.")
        return

    photo = update.message.photo[-1]
    caption = update.message.caption or "Describe this image"

    await update.message.reply_text("🤔 Analyzing image...")

    try:
        file = await photo.get_file()
        image_url = file.file_path

        conversation_id = context.user_data.get('conversation_id')
        conversation = get_or_create_conversation(user, conversation_id)
        context.user_data['conversation_id'] = conversation.id

        messages = [
            {'role': 'user', 'content': caption},
        ]

        model = AIModel.objects.filter(
            supports_vision=True, is_active=True,
        ).first()

        if not model:
            await update.message.reply_text("❌ No vision model available.")
            return

        service = get_provider_service(model.provider.slug)

        if hasattr(service, 'build_vision_content'):
            messages = [{'role': 'user', 'content': service.build_vision_content(caption, image_url, 'image')}]

        result = await service.send_message(messages=messages, model=model.model_id)
        await update.message.reply_text(result['content'], parse_mode='Markdown')
        user.use_credit(2)

    except Exception as e:
        logger.error(f'Photo analysis error: {e}')
        await update.message.reply_text(f"❌ Error: {str(e)}")


handlers = [
    MessageHandler(filters.PHOTO & ~filters.COMMAND, handle_photo),
    MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message),
]
