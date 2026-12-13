"""Tests for AI Chat app."""
import pytest
from django.test import TestCase
from apps.users.models import User
from apps.ai_chat.models import AIProvider, AIModel, Conversation, ChatMessage


class AIChatModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser', password='testpass123', telegram_id=123456789,
        )
        self.provider = AIProvider.objects.create(
            name='OpenAI', slug='openai', api_key_env='OPENAI_API_KEY',
        )
        self.model = AIModel.objects.create(
            provider=self.provider, name='GPT-4o Mini', model_id='gpt-4o-mini',
            display_name='GPT-4o Mini',
        )

    def test_conversation_creation(self):
        conv = Conversation.objects.create(
            user=self.user, title='Test Chat', model=self.model,
        )
        self.assertEqual(conv.title, 'Test Chat')
        self.assertEqual(conv.user, self.user)

    def test_message_creation(self):
        conv = Conversation.objects.create(user=self.user, title='Test')
        msg = ChatMessage.objects.create(
            conversation=conv, role='user', content='Hello',
        )
        self.assertEqual(msg.content, 'Hello')
        self.assertEqual(msg.role, 'user')

    def test_provider_str(self):
        self.assertEqual(str(self.provider), 'OpenAI')

    def test_model_str(self):
        self.assertEqual(str(self.model), 'OpenAI - GPT-4o Mini')
