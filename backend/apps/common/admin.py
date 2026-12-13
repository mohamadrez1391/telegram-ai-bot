from django.contrib import admin
from .models import ActivityLog


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ['level', 'module', 'action', 'user_id', 'ip_address', 'created_at']
    list_filter = ['level', 'module', 'created_at']
    search_fields = ['action']
    readonly_fields = ['created_at']
