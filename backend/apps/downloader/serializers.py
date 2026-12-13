from rest_framework import serializers
from .models import DownloadTask


class DownloadTaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = DownloadTask
        fields = [
            'id', 'url', 'source', 'status', 'title', 'thumbnail_url',
            'media_type', 'quality', 'file_url', 'file_size', 'duration',
            'error_message', 'progress', 'created_at', 'completed_at',
        ]
        read_only_fields = ['id', 'status', 'title', 'thumbnail_url', 'file_url', 'file_size', 'duration', 'error_message', 'progress', 'created_at', 'completed_at']


class CreateDownloadSerializer(serializers.Serializer):
    url = serializers.URLField()
    source = serializers.ChoiceField(choices=DownloadTask.SOURCE_CHOICES, default='other')
    media_type = serializers.ChoiceField(choices=['video', 'audio', 'image'], default='video')
    quality = serializers.ChoiceField(
        choices=['best', 'worst', '720p', '480p', '360p', 'mp3', 'wav'],
        default='best',
    )


class DownloadInfoSerializer(serializers.Serializer):
    url = serializers.URLField()
    source = serializers.ChoiceField(choices=DownloadTask.SOURCE_CHOICES, default='other')
