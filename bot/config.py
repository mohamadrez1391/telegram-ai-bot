"""Bot configuration and constants."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

import django
django.setup()

from config import settings

BOT_TOKEN = settings.TELEGRAM_BOT_TOKEN

# AI Model display names
AI_MODELS = {
    'openai': {
        'name': 'OpenAI',
        'models': {
            'gpt-4o': 'GPT-4o',
            'gpt-4o-mini': 'GPT-4o Mini',
            'gpt-4-turbo': 'GPT-4 Turbo',
            'gpt-3.5-turbo': 'GPT-3.5 Turbo',
        },
    },
    'gemini': {
        'name': 'Google Gemini',
        'models': {
            'gemini-2.0-flash': 'Gemini 2.0 Flash',
            'gemini-1.5-pro': 'Gemini 1.5 Pro',
            'gemini-1.5-flash': 'Gemini 1.5 Flash',
        },
    },
    'claude': {
        'name': 'Anthropic Claude',
        'models': {
            'claude-3-5-sonnet-20241022': 'Claude 3.5 Sonnet',
            'claude-3-haiku-20240307': 'Claude 3 Haiku',
        },
    },
    'deepseek': {
        'name': 'DeepSeek',
        'models': {
            'deepseek-chat': 'DeepSeek Chat',
            'deepseek-coder': 'DeepSeek Coder',
        },
    },
    'qwen': {
        'name': 'Qwen',
        'models': {
            'qwen-plus': 'Qwen Plus',
            'qwen-turbo': 'Qwen Turbo',
        },
    },
    'mistral': {
        'name': 'Mistral AI',
        'models': {
            'mistral-small-latest': 'Mistral Small',
            'mistral-large-latest': 'Mistral Large',
        },
    },
    'openrouter': {
        'name': 'OpenRouter',
        'models': {
            'openai/gpt-4o-mini': 'GPT-4o Mini (OR)',
            'anthropic/claude-3-haiku': 'Claude 3 Haiku (OR)',
            'meta-llama/llama-3.1-8b-instruct': 'Llama 3.1 8B (OR)',
        },
    },
}

# Supported languages for translation
TRANSLATION_LANGUAGES = {
    'fa': 'Persian (فارسی)',
    'en': 'English',
    'ar': 'Arabic (عربی)',
    'es': 'Spanish',
    'fr': 'French',
    'de': 'German',
    'it': 'Italian',
    'pt': 'Portuguese',
    'ru': 'Russian',
    'zh': 'Chinese',
    'ja': 'Japanese',
    'ko': 'Korean',
    'tr': 'Turkish',
    'hi': 'Hindi',
    'ur': 'Urdu',
}

# TTS Voices
TTS_VOICES = {
    'en': {'name': 'English (Aria)', 'voice': 'en-US-AriaNeural'},
    'fa': {'name': 'Persian (Dilara)', 'voice': 'fa-IR-DilaraNeural'},
    'ar': {'name': 'Arabic (Zariyah)', 'voice': 'ar-SA-ZariyahNeural'},
    'es': {'name': 'Spanish (Elvira)', 'voice': 'es-ES-ElviraNeural'},
    'fr': {'name': 'French (Denise)', 'voice': 'fr-FR-DeniseNeural'},
    'de': {'name': 'German (Katja)', 'voice': 'de-DE-KatjaNeural'},
    'ja': {'name': 'Japanese (Nanami)', 'voice': 'ja-JP-NanamiNeural'},
    'ko': {'name': 'Korean (SunHi)', 'voice': 'ko-KR-SunHiNeural'},
    'tr': {'name': 'Turkish (Emel)', 'voice': 'tr-TR-EmelNeural'},
}

# Novel genres
NOVEL_GENRES = [
    ('fantasy', 'Fantasy'),
    ('sci-fi', 'Science Fiction'),
    ('romance', 'Romance'),
    ('mystery', 'Mystery'),
    ('horror', 'Horror'),
    ('thriller', 'Thriller'),
    ('historical', 'Historical Fiction'),
    ('adventure', 'Adventure'),
    ('comedy', 'Comedy'),
    ('drama', 'Drama'),
]
