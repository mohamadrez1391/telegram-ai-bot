from django.contrib import admin
from .models import PDFTask


@admin.register(PDFTask)
class PDFTaskAdmin(admin.ModelAdmin):
    list_display = ['user', 'task_type', 'status', 'created_at']
    list_filter = ['task_type', 'status']
    raw_id_fields = ['user']
