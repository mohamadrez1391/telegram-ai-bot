from rest_framework import serializers
from .models import OCRRequest


class OCRRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = OCRRequest
        fields = ['id', 'image', 'extracted_text', 'language', 'include_tables', 'status', 'error_message', 'created_at']
        read_only_fields = ['id', 'extracted_text', 'status', 'error_message', 'created_at']


class OCRProcessSerializer(serializers.Serializer):
    language = serializers.ChoiceField(
        choices=['eng', 'fas', 'ara', 'fra', 'deu', 'spa', 'ita', 'por', 'rus', 'zho', 'jpn', 'kor'],
        default='eng',
    )
    include_tables = serializers.BooleanField(default=False)
