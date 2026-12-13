"""PDF Tools handler."""
import io
import logging
from telegram import Update
from telegram.ext import ContextTypes

from bot.utils.database import get_or_create_user

logger = logging.getLogger('bot.pdf')


async def handle_pdf(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text if update.message else ''

    if text == '📄 PDF Tools':
        context.user_data['pdf_mode'] = 'menu'
        await update.message.reply_text(
            "📄 **PDF Tools**\n\n"
            "1. Send text → I'll create a PDF\n"
            "2. Send a PDF → I'll extract text\n"
            "3. Send a PDF with 'summarize' → AI summary\n\n"
            "Choose an action by sending:\n"
            "• 'create' - Create PDF from text\n"
            "• 'extract' - Extract text from PDF\n"
            "• 'summarize' - AI summarize PDF",
            parse_mode='Markdown',
        )
        return

    if context.user_data.get('pdf_mode') == 'awaiting_text':
        context.user_data['pdf_mode'] = None
        user = get_or_create_user({
            'id': update.effective_user.id,
            'username': update.effective_user.username or '',
            'first_name': update.effective_user.first_name or '',
        })

        if not user.can_make_request():
            await update.message.reply_text("⚠️ Daily request limit reached.")
            return

        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet

            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=A4)
            styles = getSampleStyleSheet()
            story = []

            story.append(Paragraph("Document", styles['Title']))
            story.append(Spacer(1, 20))

            for line in text.split('\n'):
                if line.strip():
                    story.append(Paragraph(line, styles['Normal']))

            doc.build(story)
            buffer.seek(0)

            await update.message.reply_document(
                document=buffer, filename='document.pdf',
                caption="📄 Your PDF is ready!",
            )
            user.use_credit(1)

        except Exception as e:
            logger.error(f'PDF creation error: {e}')
            await update.message.reply_text(f"❌ PDF creation failed: {str(e)}")
        return

    if text == 'create':
        context.user_data['pdf_mode'] = 'awaiting_text'
        await update.message.reply_text("📝 Send me the text to convert to PDF:")
        return

    if text == 'extract':
        await update.message.reply_text("📎 Send me a PDF file to extract text from:")
        context.user_data['pdf_mode'] = 'awaiting_pdf'
        return

    if text == 'summarize':
        await update.message.reply_text("📎 Send me a PDF to summarize:")
        context.user_data['pdf_mode'] = 'awaiting_pdf_summary'
        return


async def handle_pdf_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message.document:
        return

    doc = update.message.document
    if not doc.file_name or not doc.file_name.endswith('.pdf'):
        return

    user = get_or_create_user({
        'id': update.effective_user.id,
        'username': update.effective_user.username or '',
        'first_name': update.effective_user.first_name or '',
    })

    if not user.can_make_request():
        await update.message.reply_text("⚠️ Daily request limit reached.")
        return

    pdf_mode = context.user_data.get('pdf_mode')

    if pdf_mode in ('awaiting_pdf', 'awaiting_pdf_summary'):
        await update.message.reply_text("📄 Processing PDF...")

        try:
            file = await doc.get_file()
            pdf_path = f"media/pdf/{user.id}_{doc.file_name}"
            await file.download_to_drive(pdf_path)

            from PyPDF2 import PdfReader
            reader = PdfReader(pdf_path)
            text = ''
            for page in reader.pages:
                text += page.extract_text() + '\n'

            if pdf_mode == 'awaiting_pdf_summary':
                from apps.ai_chat.services import OpenAIService
                service = OpenAIService()
                result = await service.send_message(
                    messages=[
                        {'role': 'system', 'content': 'Summarize the following document concisely.'},
                        {'role': 'user', 'content': text[:15000]},
                    ],
                    model='gpt-4o-mini',
                )
                await update.message.reply_text(
                    f"📄 **AI Summary:**\n\n{result['content']}",
                    parse_mode='Markdown',
                )
                context.user_data['pdf_mode'] = None
                user.use_credit(2)
            else:
                await update.message.reply_text(
                    f"📄 **Extracted Text:**\n\n{text[:4000]}",
                    parse_mode='Markdown',
                )
                context.user_data['pdf_mode'] = None
                user.use_credit(1)

        except Exception as e:
            logger.error(f'PDF processing error: {e}')
            await update.message.reply_text(f"❌ PDF processing failed: {str(e)}")
