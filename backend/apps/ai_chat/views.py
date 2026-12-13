import asyncio
import logging
from decimal import Decimal

from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.streaming import StreamingHttpResponse
from django.shortcuts import get_object_or_404

from .models import AIProvider, AIModel, Conversation, ChatMessage
from .serializers import (
    AIProviderSerializer, AIModelSerializer,
    ConversationSerializer, ConversationListSerializer,
    ChatMessageSerializer, SendMessageSerializer,
)
from .services import get_provider_service

logger = logging.getLogger('apps.ai_chat')


class AIProviderViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = AIProvider.objects.filter(is_active=True)
    serializer_class = AIProviderSerializer
    permission_classes = [permissions.IsAuthenticated]


class AIModelViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = AIModelSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = AIModel.objects.filter(is_active=True)
        provider_slug = self.request.query_params.get('provider')
        if provider_slug:
            qs = qs.filter(provider__slug=provider_slug)
        return qs


class ConversationViewSet(viewsets.ModelViewSet):
    serializer_class = ConversationSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Conversation.objects.filter(user=self.request.user, is_active=True)

    def get_serializer_class(self):
        if self.action == 'list':
            return ConversationListSerializer
        return ConversationSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['post'])
    def send_message(self, request, pk=None):
        conversation = get_object_or_404(Conversation, pk=pk, user=request.user)
        serializer = SendMessageSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        user = request.user
        if not user.can_make_request():
            return Response(
                {'error': 'Daily request limit reached'},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )

        model = conversation.model
        if not model:
            model_id = data.get('model_id')
            if model_id:
                model = get_object_or_404(AIModel, pk=model_id, is_active=True)
            else:
                return Response({'error': 'No model selected'}, status=status.HTTP_400_BAD_REQUEST)

        content = data['content']
        if data.get('content_type') == 'text' and data.get('file_url'):
            content = f"{content}\n\n[File: {data['file_url']}]"

        ChatMessage.objects.create(
            conversation=conversation, role='user', content=content,
            content_type=data.get('content_type', 'text'),
            file_url=data.get('file_url', ''),
        )

        messages = list(
            conversation.messages.exclude(role='system').order_by('created_at').values('role', 'content')
        )
        if conversation.system_prompt:
            messages.insert(0, {'role': 'system', 'content': conversation.system_prompt})

        provider_slug = model.provider.slug
        service = get_provider_service(provider_slug)

        try:
            if data.get('stream'):
                return self._stream_response(
                    service, messages, model, conversation, user,
                )

            result = asyncio.run(service.send_message(
                messages=messages,
                model=model.model_id,
                max_tokens=model.max_output_tokens,
            ))

            tokens = result.get('tokens', {})
            prompt_tokens = tokens.get('prompt_tokens', 0)
            completion_tokens = tokens.get('completion_tokens', 0)
            total_tokens = prompt_tokens + completion_tokens

            cost = (Decimal(str(prompt_tokens)) * model.cost_per_1k_input +
                    Decimal(str(completion_tokens)) * model.cost_per_1k_output) / 1000

            ChatMessage.objects.create(
                conversation=conversation, role='assistant', content=result['content'],
                model_used=model.model_id, tokens_used=total_tokens, cost=cost,
            )
            user.use_credit(1)

            return Response({
                'content': result['content'],
                'model': result.get('model', model.model_id),
                'tokens': tokens,
                'cost': str(cost),
            })

        except Exception as e:
            logger.error(f'AI request failed: {e}')
            return Response(
                {'error': f'AI request failed: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

    def _stream_response(self, service, messages, model, conversation, user):
        async def generate():
            full_content = ''
            async for chunk in service.stream_message(
                messages=messages,
                model=model.model_id,
                max_tokens=model.max_output_tokens,
            ):
                full_content += chunk
                yield f'data: {{"content": "{chunk}"}}\n\n'

            ChatMessage.objects.create(
                conversation=conversation, role='assistant', content=full_content,
                model_used=model.model_id,
            )
            user.use_credit(1)
            yield 'data: [DONE]\n\n'

        return StreamingHttpResponse(
            generate(), content_type='text/event-stream',
            headers={'Cache-Control': 'no-cache', 'X-Accel-Buffering': 'no'},
        )

    @action(detail=True, methods=['delete'])
    def clear_messages(self, request, pk=None):
        conversation = get_object_or_404(Conversation, pk=pk, user=request.user)
        conversation.messages.all().delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
