import asyncio
import logging

from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.conf import settings

from .models import STTRequest
from .serializers import STTRequestSerializer, STTTranscribeSerializer

logger = logging.getLogger('apps.stt')


class STTRequestViewSet(viewsets.ModelViewSet):
    serializer_class = STTRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return STTRequest.objects.filter(user=self.request.user)

    @action(detail=False, methods=['post'], url_path='transcribe')
    def transcribe(self, request):
        serializer = STTTranscribeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        audio_file = request.FILES.get('audio_file')
        if not audio_file:
            return Response({'error': 'audio_file is required'}, status=status.HTTP_400_BAD_REQUEST)

        user = request.user
        if not user.can_make_request():
            return Response({'error': 'Daily request limit reached'}, status=status.HTTP_429_TOO_MANY_REQUESTS)

        stt_request = STTRequest.objects.create(
            user=user, audio_file=audio_file, model=data['model'],
            language=data.get('language', 'auto'), status='processing',
        )

        try:
            model = data['model']

            if model == 'whisper-1':
                text = self._transcribe_whisper(stt_request)
            elif model == 'gemini':
                text = self._transcribe_gemini(stt_request)
            else:
                text = self._transcribe_whisper(stt_request)

            stt_request.text = text
            stt_request.status = 'completed'
            stt_request.save(update_fields=['text', 'status'])
            user.use_credit(1)

            return Response(STTRequestSerializer(stt_request).data)

        except Exception as e:
            logger.error(f'STT transcription failed: {e}')
            stt_request.status = 'failed'
            stt_request.error_message = str(e)
            stt_request.save(update_fields=['status', 'error_message'])
            return Response({'error': f'Transcription failed: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def _transcribe_whisper(self, stt_request):
        import httpx
        audio = stt_request.audio_file.open('rb')
        response = httpx.post(
            'https://api.openai.com/v1/audio/transcriptions',
            headers={'Authorization': f'Bearer {settings.OPENAI_API_KEY}'},
            files={'file': (stt_request.audio_file.name, audio, 'audio/mpeg')},
            data={'model': 'whisper-1', 'language': stt_request.language if stt_request.language != 'auto' else ''},
            timeout=120.0,
        )
        audio.close()
        response.raise_for_status()
        return response.json()['text']

    def _transcribe_gemini(self, stt_request):
        import google.generativeai as genai
        genai.configure(api_key=settings.GEMINI_API_KEY)
        model = genai.GenerativeModel('gemini-2.0-flash')
        audio = stt_request.audio_file.open('rb')
        audio_data = audio.read()
        audio.close()
        response = model.generate_content([
            'Transcribe this audio accurately. Provide the full transcription.',
            {'mime_type': 'audio/mpeg', 'data': audio_data},
        ])
        return response.text
