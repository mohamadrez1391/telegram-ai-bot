import asyncio
import logging
from pathlib import Path

from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.conf import settings

from .models import TTSVoice, TTSRequest
from .serializers import TTSVoiceSerializer, TTSRequestSerializer, TTSGenerateSerializer

logger = logging.getLogger('apps.tts')


class TTSVoiceViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = TTSVoice.objects.filter(is_active=True)
    serializer_class = TTSVoiceSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        qs = super().get_queryset()
        language = self.request.query_params.get('language')
        if language:
            qs = qs.filter(language=language)
        return qs


class TTSRequestViewSet(viewsets.ModelViewSet):
    serializer_class = TTSRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return TTSRequest.objects.filter(user=self.request.user)

    @action(detail=False, methods=['post'])
    def generate(self, request):
        serializer = TTSGenerateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        user = request.user
        if not user.can_make_request():
            return Response({'error': 'Daily request limit reached'}, status=status.HTTP_429_TOO_MANY_REQUESTS)

        voice = None
        if data.get('voice_id'):
            voice = TTSVoice.objects.filter(id=data['voice_id'], is_active=True).first()

        tts_request = TTSRequest.objects.create(
            user=user, text=data['text'], voice=voice, language=data['language'],
        )

        try:
            import edge_tts

            voice_map = {
                'en': 'en-US-AriaNeural',
                'fa': 'fa-IR-DilaraNeural',
                'ar': 'ar-SA-ZariyahNeural',
                'es': 'es-ES-ElviraNeural',
                'fr': 'fr-FR-DeniseNeural',
                'de': 'de-DE-KatjaNeural',
                'it': 'it-IT-ElsaNeural',
                'pt': 'pt-BR-FranciscaNeural',
                'ru': 'ru-RU-SvetlanaNeural',
                'zh': 'zh-CN-XiaoxiaoNeural',
                'ja': 'ja-JP-NanamiNeural',
                'ko': 'ko-KR-SunHiNeural',
                'tr': 'tr-TR-EmelNeural',
            }

            voice_name = voice_map.get(data['language'], 'en-US-AriaNeural')
            if voice:
                voice_name = voice.voice_id

            output_dir = Path(settings.MEDIA_ROOT) / 'tts' / str(user.id)
            output_dir.mkdir(parents=True, exist_ok=True)
            output_file = str(output_dir / f'{tts_request.id}.mp3')

            async def _generate():
                communicate = edge_tts.Communicate(data['text'], voice_name)
                await communicate.save(output_file)

            asyncio.run(_generate())

            tts_request.audio_file = f'tts/{user.id}/{tts_request.id}.mp3'
            tts_request.save(update_fields=['audio_file'])
            user.use_credit(1)

            return Response(TTSRequestSerializer(tts_request).data)

        except Exception as e:
            logger.error(f'TTS generation failed: {e}')
            tts_request.delete()
            return Response({'error': f'TTS failed: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
