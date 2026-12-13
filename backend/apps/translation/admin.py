from django.contrib import admin
from .models import TranslationRequest


@admin.register(TranslationRequest)
class TranslationRequestAdmin(admin.ModelAdmin):
    list_display = ['user', 'source_language', 'target_language', 'provider', 'created_at']
    list_filter = ['source_language', 'target_language', 'provider']
    search_fields = ['text', 'translated_text', 'user__username']
    raw_id_fields = ['user']
