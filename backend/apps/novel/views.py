import io
import asyncio
import logging

from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.http import HttpResponse
from django.shortcuts import get_object_or_404

from .models import Genre, Novel, Chapter
from .serializers import (
    GenreSerializer, NovelSerializer, NovelListSerializer,
    ChapterSerializer, GenerateChapterSerializer, GenerateCoverSerializer,
)
from apps.ai_chat.services import get_provider_service, OpenAIService

logger = logging.getLogger('apps.novel')


class GenreViewSet(viewsets.ModelViewSet):
    queryset = Genre.objects.all()
    serializer_class = GenreSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]


class NovelViewSet(viewsets.ModelViewSet):
    serializer_class = NovelSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Novel.objects.filter(user=self.request.user)

    def get_serializer_class(self):
        if self.action == 'list':
            return NovelListSerializer
        return NovelSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['post'])
    def generate_chapter(self, request, pk=None):
        novel = get_object_or_404(Novel, pk=pk, user=request.user)
        serializer = GenerateChapterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        prompt = data['prompt']
        context = data.get('continue_from', '')

        system_prompt = (
            f"You are writing a novel chapter. Novel title: {novel.title}\n"
            f"Genre: {novel.genre.name if novel.genre else 'General'}\n"
            f"Chapter number: {data['chapter_number']}\n"
            f"Chapter title: {data['title']}\n"
            f"Write a well-structured, engaging chapter of at least 2000 words.\n"
            f"Maintain consistency with the story so far."
        )

        if context:
            prompt = f"Continue from this text:\n{context}\n\nWrite the next part:\n{prompt}"

        messages = [
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': prompt},
        ]

        try:
            service = OpenAIService()
            result = asyncio.run(service.send_message(
                messages=messages, model='gpt-4o', max_tokens=8192,
            ))
            content = result['content']

            chapter, created = Chapter.objects.update_or_create(
                novel=novel, number=data['chapter_number'],
                defaults={
                    'title': data['title'],
                    'content': content,
                    'ai_generated': True,
                },
            )

            return Response({
                'chapter': ChapterSerializer(chapter).data,
                'created': created,
            })
        except Exception as e:
            logger.error(f'Chapter generation failed: {e}')
            return Response(
                {'error': f'Generation failed: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

    @action(detail=True, methods=['post'])
    def generate_cover(self, request, pk=None):
        novel = get_object_or_404(Novel, pk=pk, user=request.user)
        prompt = request.data.get('prompt', f'Book cover for "{novel.title}"')
        model_name = request.data.get('model', 'dall-e-3')

        try:
            service = OpenAIService()
            response = asyncio.run(service.client.post(
                'https://api.openai.com/v1/images/generations',
                headers={'Authorization': f'Bearer {service.api_key}'},
                json={'model': model_name, 'prompt': prompt, 'n': 1, 'size': '1024x1024'},
            ))
            response.raise_for_status()
            data = response.json()
            cover_url = data['data'][0]['url']
            novel.cover_image_url = cover_url
            novel.save(update_fields=['cover_image_url'])
            return Response({'cover_url': cover_url})
        except Exception as e:
            logger.error(f'Cover generation failed: {e}')
            return Response(
                {'error': f'Cover generation failed: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

    @action(detail=True, methods=['get'], url_path='export/(?P<format_type>pdf|docx)')
    def export(self, request, pk=None, format_type=None):
        novel = get_object_or_404(Novel, pk=pk, user=request.user)
        chapters = novel.chapters.order_by('number')

        if format_type == 'pdf':
            return self._export_pdf(novel, chapters)
        elif format_type == 'docx':
            return self._export_docx(novel, chapters)

    def _export_pdf(self, novel, chapters):
        from reportlab.lib.pagesizes import A4
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
        from reportlab.lib.styles import getSampleStyleSheet

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []

        story.append(Paragraph(novel.title, styles['Title']))
        story.append(Spacer(1, 20))

        for chapter in chapters:
            story.append(Paragraph(f"Chapter {chapter.number}: {chapter.title}", styles['Heading1']))
            story.append(Spacer(1, 10))
            for paragraph in chapter.content.split('\n'):
                if paragraph.strip():
                    story.append(Paragraph(paragraph, styles['Normal']))
                    story.append(Spacer(1, 6))

        doc.build(story)
        buffer.seek(0)

        response = HttpResponse(buffer, content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{novel.title}.pdf"'
        return response

    def _export_docx(self, novel, chapters):
        from docx import Document
        from docx.shared import Pt

        doc = Document()
        doc.add_heading(novel.title, 0)

        for chapter in chapters:
            doc.add_heading(f"Chapter {chapter.number}: {chapter.title}", level=1)
            for paragraph in chapter.content.split('\n'):
                if paragraph.strip():
                    p = doc.add_paragraph(paragraph)
                    p.style.font.size = Pt(12)

        buffer = io.BytesIO()
        doc.save(buffer)
        buffer.seek(0)

        response = HttpResponse(buffer, content_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
        response['Content-Disposition'] = f'attachment; filename="{novel.title}.docx"'
        return response


class ChapterViewSet(viewsets.ModelViewSet):
    serializer_class = ChapterSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        novel_id = self.kwargs.get('novel_pk')
        return Chapter.objects.filter(novel_id=novel_id, novel__user=self.request.user)

    def perform_create(self, serializer):
        novel = get_object_or_404(Novel, pk=self.kwargs['novel_pk'], user=self.request.user)
        serializer.save(novel=novel)
