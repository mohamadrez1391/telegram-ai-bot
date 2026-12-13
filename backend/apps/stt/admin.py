from django.contrib import admin
from .models import STTRequest


@admin.register(STTRequest)
class STTRequestAdmin(admin.ModelAdmin):
    list_display = ['user', 'model', 'language', 'status', 'created_at']
    list_filter = ['model', 'status', 'language']
    search_fields = ['text', 'user__username']
    raw_id_fields = ['user']
