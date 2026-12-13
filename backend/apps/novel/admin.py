from django.contrib import admin
from .models import Genre, Novel, Chapter


class ChapterInline(admin.TabularInline):
    model = Chapter
    extra = 0


@admin.register(Genre)
class GenreAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug']
    search_fields = ['name']


@admin.register(Novel)
class NovelAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'genre', 'status', 'total_chapters', 'total_words', 'created_at']
    list_filter = ['status', 'genre', 'created_at']
    search_fields = ['title', 'description']
    raw_id_fields = ['user', 'genre']
    inlines = [ChapterInline]


@admin.register(Chapter)
class ChapterAdmin(admin.ModelAdmin):
    list_display = ['novel', 'number', 'title', 'word_count', 'ai_generated', 'is_published']
    list_filter = ['ai_generated', 'is_published']
    search_fields = ['title', 'content']
    raw_id_fields = ['novel']
