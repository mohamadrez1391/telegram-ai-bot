from django.contrib import admin
from .models import DownloadTask


@admin.register(DownloadTask)
class DownloadTaskAdmin(admin.ModelAdmin):
    list_display = ['user', 'source', 'title', 'status', 'media_type', 'progress', 'created_at']
    list_filter = ['source', 'status', 'media_type', 'created_at']
    search_fields = ['url', 'title', 'user__username']
    readonly_fields = ['file_url', 'file_size', 'error_message', 'progress', 'completed_at']
    raw_id_fields = ['user']
