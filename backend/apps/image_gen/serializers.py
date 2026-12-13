from rest_framework import serializers
from .models import ImageGenerationTask


class ImageGenerationTaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = ImageGenerationTask
        fields = [
            'id', 'prompt', 'negative_prompt', 'model', 'size', 'style',
            'status', 'image_url', 'image_file', 'revised_prompt',
            'error_message', 'created_at',
        ]
        read_only_fields = ['id', 'status', 'image_url', 'image_file', 'revised_prompt', 'error_message', 'created_at']


class GenerateImageSerializer(serializers.Serializer):
    prompt = serializers.CharField(max_length=4000)
    negative_prompt = serializers.CharField(max_length=1000, required=False, allow_blank=True)
    model = serializers.ChoiceField(choices=ImageGenerationTask.MODEL_CHOICES, default='dall-e-3')
    size = serializers.ChoiceField(
        choices=['1024x1024', '1792x1024', '1024x1792', '512x512', '768x768'],
        default='1024x1024',
    )
    style = serializers.ChoiceField(
        choices=['vivid', 'natural', ''], default='vivid', required=False, allow_blank=True,
    )
