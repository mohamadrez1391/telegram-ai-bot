from django.contrib import admin
from .models import ImageGenerationTask


@admin.register(ImageGenerationTask)
class ImageGenerationTaskAdmin(admin.ModelAdmin):
    list_display = ['user', 'prompt', 'model', 'size', 'status', 'created_at']
    list_filter = ['model', 'status', 'created_at']
    search_fields = ['prompt', 'user__username']
    readonly_fields = ['image_url', 'revised_prompt', 'error_message']
    raw_id_fields = ['user']
