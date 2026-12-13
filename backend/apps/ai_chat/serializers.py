from rest_framework import serializers
from .models import AIProvider, AIModel, Conversation, ChatMessage


class AIProviderSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIProvider
        fields = ['id', 'name', 'slug', 'is_active', 'supports_vision', 'supports_streaming', 'supports_audio']
        read_only_fields = ['id']


class AIModelSerializer(serializers.ModelSerializer):
    provider_name = serializers.CharField(source='provider.name', read_only=True)

    class Meta:
        model = AIModel
        fields = [
            'id', 'provider', 'provider_name', 'name', 'model_id', 'display_name',
            'description', 'is_active', 'supports_vision', 'supports_streaming',
            'supports_audio', 'max_context_length', 'max_output_tokens',
        ]
        read_only_fields = ['id']


class ChatMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatMessage
        fields = [
            'id', 'role', 'content', 'content_type', 'file_url', 'file_name',
            'model_used', 'tokens_used', 'cost', 'created_at',
        ]
        read_only_fields = ['id', 'tokens_used', 'cost', 'created_at']


class ConversationSerializer(serializers.ModelSerializer):
    messages = ChatMessageSerializer(many=True, read_only=True)
    model_display = serializers.CharField(source='model.display_name', read_only=True, default='')

    class Meta:
        model = Conversation
        fields = [
            'id', 'title', 'model', 'model_display', 'system_prompt',
            'is_active', 'messages', 'created_at', 'updated_at',
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ConversationListSerializer(serializers.ModelSerializer):
    model_display = serializers.CharField(source='model.display_name', read_only=True, default='')
    last_message = serializers.SerializerMethodField()
    message_count = serializers.SerializerMethodField()

    class Meta:
        model = Conversation
        fields = [
            'id', 'title', 'model', 'model_display', 'last_message',
            'message_count', 'created_at', 'updated_at',
        ]

    def get_last_message(self, obj):
        msg = obj.messages.order_by('-created_at').first()
        return msg.content[:100] if msg else ''

    def get_message_count(self, obj):
        return obj.messages.count()


class SendMessageSerializer(serializers.Serializer):
    conversation_id = serializers.IntegerField(required=False)
    model_id = serializers.IntegerField(required=False)
    content = serializers.CharField()
    content_type = serializers.ChoiceField(
        choices=['text', 'image', 'audio', 'file', 'document'],
        default='text',
    )
    file_url = serializers.URLField(required=False, allow_blank=True)
    system_prompt = serializers.CharField(required=False, allow_blank=True)
    stream = serializers.BooleanField(default=False)
