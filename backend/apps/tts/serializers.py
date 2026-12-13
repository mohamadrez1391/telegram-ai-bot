from rest_framework import serializers
from .models import TTSVoice, TTSRequest


class TTSVoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = TTSVoice
        fields = ['id', 'name', 'voice_id', 'language', 'provider', 'gender', 'is_active']


class TTSRequestSerializer(serializers.ModelSerializer):
    voice_name = serializers.CharField(source='voice.name', read_only=True, default='')

    class Meta:
        model = TTSRequest
        fields = ['id', 'text', 'voice', 'voice_name', 'language', 'audio_url', 'audio_file', 'duration', 'created_at']
        read_only_fields = ['id', 'audio_url', 'audio_file', 'duration', 'created_at']


class TTSGenerateSerializer(serializers.Serializer):
    text = serializers.CharField(max_length=5000)
    voice_id = serializers.IntegerField(required=False)
    language = serializers.ChoiceField(
        choices=['en', 'fa', 'ar', 'es', 'fr', 'de', 'it', 'pt', 'ru', 'zh', 'ja', 'ko', 'tr'],
        default='en',
    )
