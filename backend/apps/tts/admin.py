from django.contrib import admin
from .models import TTSVoice, TTSRequest


@admin.register(TTSVoice)
class TTSVoiceAdmin(admin.ModelAdmin):
    list_display = ['name', 'voice_id', 'language', 'provider', 'gender', 'is_active']
    list_filter = ['language', 'provider', 'is_active']
    search_fields = ['name', 'voice_id']


@admin.register(TTSRequest)
class TTSRequestAdmin(admin.ModelAdmin):
    list_display = ['user', 'text', 'voice', 'language', 'created_at']
    list_filter = ['language', 'created_at']
    search_fields = ['text', 'user__username']
    raw_id_fields = ['user', 'voice']
