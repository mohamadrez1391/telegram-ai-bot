from django.contrib import admin
from .models import AIProvider, AIModel, Conversation, ChatMessage


class AIModelInline(admin.TabularInline):
    model = AIModel
    extra = 0


@admin.register(AIProvider)
class AIProviderAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'is_active', 'supports_vision', 'supports_streaming']
    list_filter = ['is_active', 'supports_vision', 'supports_streaming']
    search_fields = ['name', 'slug']
    inlines = [AIModelInline]


@admin.register(AIModel)
class AIModelAdmin(admin.ModelAdmin):
    list_display = ['display_name', 'provider', 'model_id', 'is_active', 'supports_vision']
    list_filter = ['provider', 'is_active', 'supports_vision']
    search_fields = ['name', 'model_id', 'display_name']


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'model', 'is_active', 'created_at', 'updated_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['title', 'user__username']
    raw_id_fields = ['user', 'model']


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ['conversation', 'role', 'content_type', 'model_used', 'tokens_used', 'created_at']
    list_filter = ['role', 'content_type', 'created_at']
    search_fields = ['content']
    raw_id_fields = ['conversation']
    readonly_fields = ['created_at']
