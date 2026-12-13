from rest_framework import serializers
from .models import STTRequest


class STTRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = STTRequest
        fields = ['id', 'audio_file', 'model', 'language', 'text', 'status', 'error_message', 'created_at']
        read_only_fields = ['id', 'text', 'status', 'error_message', 'created_at']


class STTTranscribeSerializer(serializers.Serializer):
    model = serializers.ChoiceField(choices=STTRequest.MODEL_CHOICES, default='whisper-1')
    language = serializers.ChoiceField(
        choices=['auto', 'en', 'fa', 'ar', 'es', 'fr', 'de', 'it', 'pt', 'ru', 'zh', 'ja', 'ko', 'tr'],
        default='auto',
    )
