from django.contrib import admin
from .models import OCRRequest


@admin.register(OCRRequest)
class OCRRequestAdmin(admin.ModelAdmin):
    list_display = ['user', 'language', 'include_tables', 'status', 'created_at']
    list_filter = ['language', 'status']
    search_fields = ['extracted_text', 'user__username']
    raw_id_fields = ['user']
