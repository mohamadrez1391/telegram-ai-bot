from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, UserActivity


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = [
        'username', 'email', 'telegram_id', 'role', 'credits',
        'is_subscribed', 'created_at',
    ]
    list_filter = ['role', 'is_subscribed', 'created_at']
    search_fields = ['username', 'email', 'telegram_id', 'telegram_username']
    ordering = ['-created_at']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('Telegram', {'fields': ('telegram_id', 'telegram_username', 'telegram_first_name', 'telegram_last_name', 'telegram_photo_url')}),
        ('Bot Settings', {'fields': ('role', 'credits', 'daily_requests_limit', 'preferred_ai_model', 'preferred_language', 'system_prompt')}),
        ('Subscription', {'fields': ('is_subscribed', 'subscription_type', 'subscription_end')}),
    )


@admin.register(UserActivity)
class UserActivityAdmin(admin.ModelAdmin):
    list_display = ['user', 'action', 'created_at']
    list_filter = ['action', 'created_at']
    search_fields = ['user__username', 'action']
    readonly_fields = ['created_at']
