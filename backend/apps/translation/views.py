import logging

from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.conf import settings

from .models import TranslationRequest
from .serializers import TranslationRequestSerializer, TranslateSerializer

logger = logging.getLogger('apps.translation')

LANGUAGES = {
    'en': 'English', 'fa': 'Persian', 'ar': 'Arabic', 'es': 'Spanish',
    'fr': 'French', 'de': 'German', 'it': 'Italian', 'pt': 'Portuguese',
    'ru': 'Russian', 'zh': 'Chinese', 'ja': 'Japanese', 'ko': 'Korean',
    'tr': 'Turkish', 'hi': 'Hindi', 'ur': 'Urdu', 'nl': 'Dutch',
    'pl': 'Polish', 'sv': 'Swedish', 'da': 'Danish', 'fi': 'Finnish',
    'no': 'Norwegian', 'cs': 'Czech', 'el': 'Greek', 'he': 'Hebrew',
    'th': 'Thai', 'vi': 'Vietnamese', 'id': 'Indonesian', 'ms': 'Malay',
    'uk': 'Ukrainian', 'bg': 'Bulgarian', 'ro': 'Romanian', 'hu': 'Hungarian',
    'sk': 'Slovak', 'hr': 'Croatian', 'sl': 'Slovenian', 'et': 'Estonian',
    'lv': 'Latvian', 'lt': 'Lithuanian', 'ca': 'Catalan', 'gl': 'Galician',
    'eu': 'Basque', 'af': 'Afrikaans', 'sw': 'Swahili', 'tl': 'Filipino',
    'bn': 'Bengali', 'ta': 'Tamil', 'te': 'Telugu', 'ml': 'Malayalam',
    'kn': 'Kannada', 'gu': 'Gujarati', 'pa': 'Punjabi', 'mr': 'Marathi',
    'ne': 'Nepali', 'si': 'Sinhala', 'my': 'Myanmar', 'ka': 'Georgian',
    'am': 'Amharic', 'yo': 'Yoruba', 'zu': 'Zulu', 'ha': 'Hausa',
    'ig': 'Igbo', 'so': 'Somali', 'mg': 'Malagasy', 'sn': 'Shona',
    'cy': 'Welsh', 'ga': 'Irish', 'mt': 'Maltese', 'is': 'Icelandic',
    'mk': 'Macedonian', 'sq': 'Albanian', 'sr': 'Serbian', 'bs': 'Bosnian',
    'me': 'Montenegrin', 'kk': 'Kazakh', 'uz': 'Uzbek', 'ky': 'Kyrgyz',
    'mn': 'Mongolian', 'tg': 'Tajik', 'tk': 'Turkmen', 'ps': 'Pashto',
    'sd': 'Sindhi', 'km': 'Khmer', 'lo': 'Lao', 'hy': 'Armenian',
    'az': 'Azerbaijani', 'rw': 'Kinyarwanda', 'mg': 'Malagasy',
}


class TranslationRequestViewSet(viewsets.ModelViewSet):
    serializer_class = TranslationRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return TranslationRequest.objects.filter(user=self.request.user)

    @action(detail=False, methods=['post'])
    def translate(self, request):
        serializer = TranslateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        user = request.user
        if not user.can_make_request():
            return Response({'error': 'Daily request limit reached'}, status=status.HTTP_429_TOO_MANY_REQUESTS)

        text = data['text']
        source = data['source_language']
        target = data['target_language']
        provider = data.get('provider', 'google')

        translated = ''
        try:
            if provider == 'deepl' and settings.DEEPL_API_KEY:
                translated = self._translate_deepl(text, source, target)
            else:
                translated = self._translate_google(text, source, target)

            req = TranslationRequest.objects.create(
                user=user, text=text, source_language=source,
                target_language=target, translated_text=translated, provider=provider,
            )
            user.use_credit(1)

            return Response(TranslationRequestSerializer(req).data)

        except Exception as e:
            logger.error(f'Translation failed: {e}')
            return Response({'error': f'Translation failed: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def _translate_google(self, text: str, source: str, target: str) -> str:
        from deep_translator import GoogleTranslator
        src = '' if source == 'auto' else source
        return GoogleTranslator(source=src, target=target).translate(text)

    def _translate_deepl(self, text: str, source: str, target: str) -> str:
        import httpx
        response = httpx.post(
            'https://api-free.deepl.com/v2/translate',
            data={
                'auth_key': settings.DEEPL_API_KEY,
                'text': text,
                'source_lang': source.upper() if source != 'auto' else '',
                'target_lang': target.upper(),
            },
            timeout=30.0,
        )
        response.raise_for_status()
        return response.json()['translations'][0]['text']

    @action(detail=False, methods=['get'])
    def languages(self, request):
        return Response(LANGUAGES)
