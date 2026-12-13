"""Database utility functions for the bot."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django
django.setup()

from django.contrib.auth import get_user_model
from django.utils import timezone
from apps.ai_chat.models import AIModel, AIProvider, Conversation, ChatMessage
from apps.novel.models import Novel, Chapter, Genre

User = get_user_model()


def init_db():
    """Initialize database with default data."""
    _create_default_providers()
    _create_default_genres()


def _create_default_providers():
    providers = [
        {
            'name': 'OpenAI', 'slug': 'openai', 'api_key_env': 'OPENAI_API_KEY',
            'supports_vision': True, 'supports_streaming': True, 'supports_audio': True,
            'models': [
                ('GPT-4o', 'gpt-4o', True, 128000, 4096, 0.0025, 0.01),
                ('GPT-4o Mini', 'gpt-4o-mini', True, 128000, 16384, 0.00015, 0.0006),
                ('GPT-4 Turbo', 'gpt-4-turbo', True, 128000, 4096, 0.01, 0.03),
                ('GPT-3.5 Turbo', 'gpt-3.5-turbo', False, 16385, 4096, 0.0005, 0.0015),
            ],
        },
        {
            'name': 'Google Gemini', 'slug': 'gemini', 'api_key_env': 'GEMINI_API_KEY',
            'supports_vision': True, 'supports_streaming': True, 'supports_audio': True,
            'models': [
                ('Gemini 2.0 Flash', 'gemini-2.0-flash', True, 1048576, 8192, 0.000075, 0.0003),
                ('Gemini 1.5 Pro', 'gemini-1.5-pro', True, 2097152, 8192, 0.00125, 0.005),
                ('Gemini 1.5 Flash', 'gemini-1.5-flash', True, 1048576, 8192, 0.000075, 0.0003),
            ],
        },
        {
            'name': 'Anthropic Claude', 'slug': 'claude', 'api_key_env': 'ANTHROPIC_API_KEY',
            'supports_vision': True, 'supports_streaming': True, 'supports_audio': False,
            'models': [
                ('Claude 3.5 Sonnet', 'claude-3-5-sonnet-20241022', True, 200000, 8192, 0.003, 0.015),
                ('Claude 3 Haiku', 'claude-3-haiku-20240307', True, 200000, 4096, 0.00025, 0.00125),
            ],
        },
        {
            'name': 'DeepSeek', 'slug': 'deepseek', 'api_key_env': 'DEEPSEEK_API_KEY',
            'supports_vision': False, 'supports_streaming': True, 'supports_audio': False,
            'models': [
                ('DeepSeek Chat', 'deepseek-chat', False, 64000, 4096, 0.00014, 0.00028),
                ('DeepSeek Coder', 'deepseek-coder', False, 64000, 4096, 0.00014, 0.00028),
            ],
        },
        {
            'name': 'Qwen', 'slug': 'qwen', 'api_key_env': 'QWEN_API_KEY',
            'supports_vision': False, 'supports_streaming': True, 'supports_audio': False,
            'models': [
                ('Qwen Plus', 'qwen-plus', False, 131072, 8192, 0.0004, 0.0012),
                ('Qwen Turbo', 'qwen-turbo', False, 100000, 8192, 0.0002, 0.0006),
            ],
        },
        {
            'name': 'Mistral AI', 'slug': 'mistral', 'api_key_env': 'MISTRAL_API_KEY',
            'supports_vision': False, 'supports_streaming': True, 'supports_audio': False,
            'models': [
                ('Mistral Small', 'mistral-small-latest', False, 32000, 8192, 0.0002, 0.0006),
                ('Mistral Large', 'mistral-large-latest', False, 128000, 8192, 0.003, 0.009),
            ],
        },
        {
            'name': 'OpenRouter', 'slug': 'openrouter', 'api_key_env': 'OPENROUTER_API_KEY',
            'supports_vision': True, 'supports_streaming': True, 'supports_audio': False,
            'models': [
                ('GPT-4o Mini (OR)', 'openai/gpt-4o-mini', True, 128000, 16384, 0.00015, 0.0006),
                ('Claude 3 Haiku (OR)', 'anthropic/claude-3-haiku', True, 200000, 4096, 0.00025, 0.00125),
                ('Llama 3.1 8B (OR)', 'meta-llama/llama-3.1-8b-instruct', False, 128000, 4096, 0.0001, 0.0001),
            ],
        },
    ]

    for provider_data in providers:
        provider, _ = AIProvider.objects.update_or_create(
            slug=provider_data['slug'],
            defaults={
                'name': provider_data['name'],
                'api_key_env': provider_data['api_key_env'],
                'supports_vision': provider_data['supports_vision'],
                'supports_streaming': provider_data['supports_streaming'],
                'supports_audio': provider_data['supports_audio'],
            },
        )
        for model_data in provider_data['models']:
            AIModel.objects.update_or_create(
                provider=provider, model_id=model_data[1],
                defaults={
                    'name': model_data[0], 'display_name': model_data[0],
                    'supports_vision': model_data[2],
                    'max_context_length': model_data[3],
                    'max_output_tokens': model_data[4],
                    'cost_per_1k_input': model_data[5],
                    'cost_per_1k_output': model_data[6],
                },
            )


def _create_default_genres():
    genres = [
        ('fantasy', 'Fantasy', 'Magical and mythical worlds'),
        ('sci-fi', 'Science Fiction', 'Future and technology'),
        ('romance', 'Romance', 'Love stories'),
        ('mystery', 'Mystery', 'Suspense and investigation'),
        ('horror', 'Horror', 'Scary and thrilling'),
        ('thriller', 'Thriller', 'Tension and excitement'),
        ('historical', 'Historical Fiction', 'Past eras'),
        ('adventure', 'Adventure', 'Action and exploration'),
        ('comedy', 'Comedy', 'Humor and fun'),
        ('drama', 'Drama', 'Emotional stories'),
    ]
    for slug, name, desc in genres:
        Genre.objects.update_or_create(slug=slug, defaults={'name': name, 'description': desc})


def get_or_create_user(telegram_data: dict):
    return User.get_or_create_from_telegram(telegram_data)


def get_user_conversations(user):
    return Conversation.objects.filter(user=user, is_active=True).order_by('-updated_at')


def get_or_create_conversation(user, conversation_id=None):
    if conversation_id:
        return Conversation.objects.get(id=conversation_id, user=user)
    return Conversation.objects.create(user=user, title='New Chat')
