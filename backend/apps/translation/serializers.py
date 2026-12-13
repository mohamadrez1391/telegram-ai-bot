from rest_framework import serializers
from .models import TranslationRequest


class TranslationRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = TranslationRequest
        fields = ['id', 'text', 'source_language', 'target_language', 'translated_text', 'provider', 'created_at']
        read_only_fields = ['id', 'translated_text', 'created_at']


class TranslateSerializer(serializers.Serializer):
    text = serializers.CharField(max_length=10000)
    source_language = serializers.CharField(max_length=10, default='auto')
    target_language = serializers.CharField(max_length=10)
    provider = serializers.ChoiceField(
        choices=['google', 'deepl', 'linguee'], default='google',
    )
