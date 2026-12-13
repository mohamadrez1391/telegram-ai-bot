import re
import logging

from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from .models import DownloadTask
from .serializers import DownloadTaskSerializer, CreateDownloadSerializer, DownloadInfoSerializer
from .tasks import process_download

logger = logging.getLogger('apps.downloader')

SOURCE_PATTERNS = {
    'youtube': r'(youtube\.com|youtu\.be)',
    'instagram': r'instagram\.com',
    'tiktok': r'(tiktok\.com|vm\.tiktok\.com)',
    'facebook': r'(facebook\.com|fb\.watch)',
    'pinterest': r'pinterest\.(com|ca|co\.uk|de|fr)',
    'twitter': r'(twitter\.com|x\.com)',
    'threads': r'threads\.net',
}


def detect_source(url: str) -> str:
    for source, pattern in SOURCE_PATTERNS.items():
        if re.search(pattern, url):
            return source
    return 'other'


class DownloadTaskViewSet(viewsets.ModelViewSet):
    serializer_class = DownloadTaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return DownloadTask.objects.filter(user=self.request.user)

    @action(detail=False, methods=['post'])
    def create_download(self, request):
        serializer = CreateDownloadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        url = data['url']
        source = data.get('source') or detect_source(url)

        task = DownloadTask.objects.create(
            user=request.user, url=url, source=source,
            media_type=data.get('media_type', 'video'),
            quality=data.get('quality', 'best'),
        )

        process_download.delay(task.id)

        return Response(DownloadTaskSerializer(task).data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=['post'])
    def get_info(self, request):
        serializer = DownloadInfoSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        url = data['url']
        source = data.get('source') or detect_source(url)

        try:
            if source == 'youtube':
                import yt_dlp
                with yt_dlp.YoutubeDL({'quiet': True}) as ydl:
                    info = ydl.extract_info(url, download=False)
                    formats = []
                    for f in info.get('formats', []):
                        if f.get('height'):
                            formats.append({
                                'format_id': f['format_id'],
                                'quality': f'{f["height"]}p',
                                'ext': f.get('ext', ''),
                                'filesize': f.get('filesize', 0),
                            })

                    return Response({
                        'title': info.get('title', ''),
                        'thumbnail': info.get('thumbnail', ''),
                        'duration': info.get('duration', 0),
                        'formats': formats[:20],
                        'source': source,
                    })
            else:
                return Response({
                    'source': source,
                    'message': 'Direct download available',
                })
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['get'])
    def status_check(self, request, pk=None):
        task = get_object_or_404(DownloadTask, pk=pk, user=request.user)
        return Response({
            'status': task.status,
            'progress': task.progress,
            'file_url': task.file_url,
            'error_message': task.error_message,
        })
