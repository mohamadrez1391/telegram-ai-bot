import io
import asyncio
import logging

from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.http import HttpResponse
from django.conf import settings

from .models import PDFTask
from .serializers import PDFTaskSerializer, TextToPDFSerializer, SummarizePDFSerializer

logger = logging.getLogger('apps.pdf_tools')


class PDFTaskViewSet(viewsets.ModelViewSet):
    serializer_class = PDFTaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return PDFTask.objects.filter(user=self.request.user)

    @action(detail=False, methods=['post'], url_path='text-to-pdf')
    def text_to_pdf(self, request):
        serializer = TextToPDFSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        user = request.user
        if not user.can_make_request():
            return Response({'error': 'Daily request limit reached'}, status=status.HTTP_429_TOO_MANY_REQUESTS)

        task = PDFTask.objects.create(
            user=user, task_type='text_to_pdf', input_text=data['text'], status='processing',
        )

        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet

            buffer = io.BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=A4)
            styles = getSampleStyleSheet()
            story = []

            story.append(Paragraph(data.get('title', 'Document'), styles['Title']))
            story.append(Spacer(1, 20))

            for line in data['text'].split('\n'):
                if line.strip():
                    story.append(Paragraph(line, styles['Normal']))

            doc.build(story)
            buffer.seek(0)

            from django.core.files.base import ContentFile
            task.output_file.save(f'{task.id}.pdf', ContentFile(buffer.read()), save=False)
            task.status = 'completed'
            task.save()
            user.use_credit(1)

            return Response(PDFTaskSerializer(task).data)

        except Exception as e:
            logger.error(f'PDF generation failed: {e}')
            task.status = 'failed'
            task.error_message = str(e)
            task.save()
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['post'], url_path='extract-text')
    def extract_text(self, request):
        pdf_file = request.FILES.get('file')
        if not pdf_file:
            return Response({'error': 'file is required'}, status=status.HTTP_400_BAD_REQUEST)

        user = request.user
        if not user.can_make_request():
            return Response({'error': 'Daily request limit reached'}, status=status.HTTP_429_TOO_MANY_REQUESTS)

        task = PDFTask.objects.create(
            user=user, task_type='extract_text', input_file=pdf_file, status='processing',
        )

        try:
            from PyPDF2 import PdfReader

            reader = PdfReader(task.input_file)
            text = ''
            for page in reader.pages:
                text += page.extract_text() + '\n'

            task.output_text = text.strip()
            task.status = 'completed'
            task.save()
            user.use_credit(1)

            return Response(PDFTaskSerializer(task).data)

        except Exception as e:
            logger.error(f'PDF extraction failed: {e}')
            task.status = 'failed'
            task.error_message = str(e)
            task.save()
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['post'], url_path='summarize')
    def summarize(self, request):
        serializer = SummarizePDFSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        pdf_file = request.FILES.get('file')
        if not pdf_file:
            return Response({'error': 'file is required'}, status=status.HTTP_400_BAD_REQUEST)

        user = request.user
        if not user.can_make_request():
            return Response({'error': 'Daily request limit reached'}, status=status.HTTP_429_TOO_MANY_REQUESTS)

        task = PDFTask.objects.create(
            user=user, task_type='summarize', input_file=pdf_file, status='processing',
        )

        try:
            from PyPDF2 import PdfReader
            from apps.ai_chat.services import OpenAIService

            reader = PdfReader(task.input_file)
            text = ''
            for page in reader.pages:
                text += page.extract_text() + '\n'

            if len(text) > 30000:
                text = text[:30000]

            service = OpenAIService()
            result = asyncio.run(service.send_message(
                messages=[
                    {'role': 'system', 'content': 'You are a helpful assistant that summarizes documents.'},
                    {'role': 'user', 'content': f'Summarize the following document in {serializer.validated_data["max_length"]} words:\n\n{text}'},
                ],
                model='gpt-4o-mini',
                max_tokens=2000,
            ))

            task.output_text = result['content']
            task.status = 'completed'
            task.save()
            user.use_credit(2)

            return Response(PDFTaskSerializer(task).data)

        except Exception as e:
            logger.error(f'PDF summarization failed: {e}')
            task.status = 'failed'
            task.error_message = str(e)
            task.save()
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=True, methods=['get'])
    def download(self, request, pk=None):
        task = self.get_object()
        if task.output_file:
            response = HttpResponse(task.output_file.open('rb'), content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="output_{task.id}.pdf"'
            return response
        return Response({'error': 'No output file'}, status=status.HTTP_404_NOT_FOUND)
