from rest_framework import serializers
from .models import Genre, Novel, Chapter


class GenreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Genre
        fields = ['id', 'name', 'slug', 'description']


class ChapterSerializer(serializers.ModelSerializer):
    class Meta:
        model = Chapter
        fields = [
            'id', 'novel', 'number', 'title', 'content', 'summary',
            'is_published', 'ai_generated', 'word_count', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'word_count', 'created_at', 'updated_at']


class NovelSerializer(serializers.ModelSerializer):
    genre_name = serializers.CharField(source='genre.name', read_only=True, default='')
    chapters = ChapterSerializer(many=True, read_only=True)
    total_chapters = serializers.IntegerField(read_only=True)
    total_words = serializers.IntegerField(read_only=True)

    class Meta:
        model = Novel
        fields = [
            'id', 'title', 'description', 'genre', 'genre_name', 'cover_image_url',
            'status', 'language', 'target_audience', 'chapters', 'total_chapters',
            'total_words', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class NovelListSerializer(serializers.ModelSerializer):
    genre_name = serializers.CharField(source='genre.name', read_only=True, default='')
    total_chapters = serializers.IntegerField(read_only=True)
    total_words = serializers.IntegerField(read_only=True)

    class Meta:
        model = Novel
        fields = [
            'id', 'title', 'description', 'genre', 'genre_name', 'status',
            'total_chapters', 'total_words', 'created_at', 'updated_at',
        ]


class GenerateChapterSerializer(serializers.Serializer):
    novel_id = serializers.IntegerField()
    chapter_number = serializers.IntegerField(min_value=1)
    title = serializers.CharField(max_length=255)
    prompt = serializers.CharField()
    model_id = serializers.IntegerField(required=False)
    continue_from = serializers.CharField(required=False, allow_blank=True)


class GenerateCoverSerializer(serializers.Serializer):
    novel_id = serializers.IntegerField()
    prompt = serializers.CharField(required=False, allow_blank=True)
    model = serializers.CharField(default='dall-e-3')
