"""Image Generation handler."""
import asyncio
import logging
from telegram import Update
from telegram.ext import ContextTypes

from bot.utils.database import get_or_create_user
from apps.image_gen.models import ImageGenerationTask
from apps.ai_chat.services import OpenAIService

logger = logging.getLogger('bot.image_gen')


async def handle_image_gen(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text if update.message else ''
    if text != '🎨 Image Generation':
        if context.user_data.get('awaiting_image_prompt'):
            await generate_image(update, context, text)
            return
        return

    context.user_data['awaiting_image_prompt'] = True
    await update.message.reply_text(
        "🎨 **Image Generation**\n\n"
        "Describe the image you want to create.\n"
        "Be as detailed as possible!\n\n"
        "Example: 'A beautiful sunset over a mountain lake, photorealistic, 4K'",
        parse_mode='Markdown',
    )


async def generate_image(update: Update, context: ContextTypes.DEFAULT_TYPE, prompt: str):
    context.user_data['awaiting_image_prompt'] = False

    user = get_or_create_user({
        'id': update.effective_user.id,
        'username': update.effective_user.username or '',
        'first_name': update.effective_user.first_name or '',
    })

    if not user.can_make_request():
        await update.message.reply_text("⚠️ Daily request limit reached.")
        return

    task = ImageGenerationTask.objects.create(
        user=user, prompt=prompt, model='dall-e-3', size='1024x1024', status='processing',
    )

    await update.message.reply_text("🎨 Generating image...")

    try:
        service = OpenAIService()
        response = await service.client.post(
            'https://api.openai.com/v1/images/generations',
            headers={'Authorization': f'Bearer {service.api_key}'},
            json={'model': 'dall-e-3', 'prompt': prompt, 'n': 1, 'size': '1024x1024'},
            timeout=120.0,
        )
        response.raise_for_status()
        data = response.json()
        image_url = data['data'][0]['url']

        task.image_url = image_url
        task.status = 'completed'
        task.save()
        user.use_credit(2)

        await update.message.reply_photo(
            photo=image_url,
            caption=f"🎨 **Generated Image**\n\nPrompt: {prompt[:200]}",
            parse_mode='Markdown',
        )

    except Exception as e:
        logger.error(f'Image generation error: {e}')
        task.status = 'failed'
        task.error_message = str(e)
        task.save()
        await update.message.reply_text(f"❌ Image generation failed: {str(e)}")
