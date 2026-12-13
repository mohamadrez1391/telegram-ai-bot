"""Novel Writer handler."""
import asyncio
import logging
from telegram import Update
from telegram.ext import ContextTypes, MessageHandler, filters, CallbackQueryHandler

from bot.keyboards.inline import novel_genre_keyboard, back_button
from bot.utils.database import get_or_create_user
from apps.novel.models import Novel, Chapter, Genre
from apps.ai_chat.services import OpenAIService

logger = logging.getLogger('bot.novel')


async def handle_novel_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text if update.message else ''
    user = get_or_create_user({
        'id': update.effective_user.id,
        'username': update.effective_user.username or '',
        'first_name': update.effective_user.first_name or '',
    })

    if text == '📝 Novel Writer':
        novels = Novel.objects.filter(user=user)
        if novels.exists():
            msg = "📚 **Your Novels**\n\n"
            for n in novels[:10]:
                msg += f"📖 {n.title} ({n.status}) - {n.total_chapters} chapters\n"
            msg += "\nType a novel title to create a new one."
        else:
            msg = (
                "📝 **Novel Writer**\n\n"
                "You don't have any novels yet.\n"
                "Type a novel title to create one!"
            )
        await update.message.reply_text(msg, parse_mode='Markdown')
        return

    # Create new novel with the typed title
    context.user_data['awaiting_novel_title'] = True
    context.user_data['new_novel_title'] = text
    await update.message.reply_text(
        f"📖 Great! Creating **{text}**\n\nChoose a genre:",
        reply_markup=novel_genre_keyboard(), parse_mode='Markdown',
    )


async def handle_novel_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data.startswith('novel_genre:'):
        genre_slug = query.data.split(':')[1]
        user = get_or_create_user({
            'id': query.from_user.id,
            'username': query.from_user.username or '',
            'first_name': query.from_user.first_name or '',
        })

        title = context.user_data.get('new_novel_title', 'Untitled Novel')
        genre = Genre.objects.filter(slug=genre_slug).first()

        novel = Novel.objects.create(
            user=user, title=title, genre=genre,
            description=f"A {genre_slug} novel",
        )

        context.user_data['current_novel_id'] = novel.id
        context.user_data['awaiting_novel_title'] = False

        await query.edit_message_text(
            f"✅ Novel **{title}** created!\n\n"
            f"Genre: {genre.name if genre else 'General'}\n\n"
            f"Send me a prompt to generate the first chapter.\n"
            f"Example: 'Write Chapter 1: The Beginning - A fantasy adventure about...'",
            parse_mode='Markdown',
        )
        return

    if query.data == 'back_main':
        await query.message.delete()
        return


async def handle_novel_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.user_data.get('current_novel_id'):
        return

    text = update.message.text
    user = get_or_create_user({
        'id': update.effective_user.id,
        'username': update.effective_user.username or '',
        'first_name': update.effective_user.first_name or '',
    })

    if not user.can_make_request():
        await update.message.reply_text("⚠️ Daily request limit reached.")
        return

    novel = Novel.objects.filter(id=context.user_data['current_novel_id'], user=user).first()
    if not novel:
        await update.message.reply_text("❌ Novel not found.")
        return

    await update.message.reply_text("✍️ Writing chapter...")

    try:
        last_chapter = novel.chapters.order_by('-number').first()
        chapter_number = (last_chapter.number + 1) if last_chapter else 1

        context_parts = ""
        if last_chapter:
            context_parts = f"\nPrevious chapter summary: {last_chapter.summary[:500]}\n"

        system_prompt = (
            f"You are writing a novel titled '{novel.title}'.\n"
            f"Genre: {novel.genre.name if novel.genre else 'General'}\n"
            f"Write Chapter {chapter_number} based on the user's prompt.\n"
            f"Make it at least 1500 words with rich descriptions.\n"
            f"{context_parts}"
        )

        service = OpenAIService()
        result = await service.send_message(
            messages=[
                {'role': 'system', 'content': system_prompt},
                {'role': 'user', 'content': text},
            ],
            model='gpt-4o',
            max_tokens=8192,
        )

        content = result['content']
        title = f"Chapter {chapter_number}"
        summary = content[:200]

        chapter = Chapter.objects.create(
            novel=novel, number=chapter_number, title=title,
            content=content, summary=summary, ai_generated=True,
        )

        preview = content[:2000] + "..." if len(content) > 2000 else content
        await update.message.reply_text(
            f"📖 **{title}** written! ({chapter.word_count} words)\n\n{preview}",
            parse_mode='Markdown',
        )
        user.use_credit(5)

    except Exception as e:
        logger.error(f'Novel generation error: {e}')
        await update.message.reply_text(f"❌ Error: {str(e)}")


handlers = [
    CallbackQueryHandler(handle_novel_callback, pattern='^novel_genre:'),
    MessageHandler(filters.TEXT & ~filters.COMMAND, lambda u, c: None),
]
