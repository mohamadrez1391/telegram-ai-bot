"""Bot keyboards (inline and reply)."""
from telegram import (
    InlineKeyboardButton, InlineKeyboardMarkup,
    ReplyKeyboardMarkup, KeyboardButton,
)

from bot.config import AI_MODELS, TRANSLATION_LANGUAGES, TTS_VOICES, NOVEL_GENRES


def main_menu_keyboard():
    keyboard = [
        [KeyboardButton("💬 Chat with AI"), KeyboardButton("📝 Novel Writer")],
        [KeyboardButton("📥 Downloader"), KeyboardButton("🎨 Image Generation")],
        [KeyboardButton("🔊 Text to Speech"), KeyboardButton("🎤 Speech to Text")],
        [KeyboardButton("🌐 Translation"), KeyboardButton("📋 OCR")],
        [KeyboardButton("📄 PDF Tools"), KeyboardButton("⚙️ Settings")],
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def ai_provider_keyboard():
    keyboard = []
    row = []
    for slug, provider in AI_MODELS.items():
        row.append(InlineKeyboardButton(provider['name'], callback_data=f'ai_provider:{slug}'))
        if len(row) == 2:
            keyboard.append(row)
            row = []
    if row:
        keyboard.append(row)
    keyboard.append([InlineKeyboardButton("🔙 Back", callback_data='back_main')])
    return InlineKeyboardMarkup(keyboard)


def ai_model_keyboard(provider_slug: str):
    provider = AI_MODELS.get(provider_slug, {})
    keyboard = []
    for model_id, display_name in provider.get('models', {}).items():
        keyboard.append([InlineKeyboardButton(display_name, callback_data=f'ai_model:{provider_slug}:{model_id}')])
    keyboard.append([InlineKeyboardButton("🔙 Back", callback_data='ai_providers')])
    return InlineKeyboardMarkup(keyboard)


def settings_keyboard():
    keyboard = [
        [InlineKeyboardButton("🤖 Change AI Model", callback_data='ai_providers')],
        [InlineKeyboardButton("📝 System Prompt", callback_data='set_system_prompt')],
        [InlineKeyboardButton("🌐 Language", callback_data='set_language')],
        [InlineKeyboardButton("💳 Credits", callback_data='show_credits')],
        [InlineKeyboardButton("🔙 Back", callback_data='back_main')],
    ]
    return InlineKeyboardMarkup(keyboard)


def translation_language_keyboard():
    keyboard = []
    row = []
    for code, name in TRANSLATION_LANGUAGES.items():
        row.append(InlineKeyboardButton(name, callback_data=f'translate_lang:{code}'))
        if len(row) == 2:
            keyboard.append(row)
            row = []
    if row:
        keyboard.append(row)
    keyboard.append([InlineKeyboardButton("🔙 Back", callback_data='back_main')])
    return InlineKeyboardMarkup(keyboard)


def tts_voice_keyboard():
    keyboard = []
    for code, voice in TTS_VOICES.items():
        keyboard.append([InlineKeyboardButton(voice['name'], callback_data=f'tts_voice:{code}')])
    keyboard.append([InlineKeyboardButton("🔙 Back", callback_data='back_main')])
    return InlineKeyboardMarkup(keyboard)


def novel_genre_keyboard():
    keyboard = []
    row = []
    for slug, name in NOVEL_GENRES:
        row.append(InlineKeyboardButton(name, callback_data=f'novel_genre:{slug}'))
        if len(row) == 2:
            keyboard.append(row)
            row = []
    if row:
        keyboard.append(row)
    keyboard.append([InlineKeyboardButton("🔙 Back", callback_data='back_main')])
    return InlineKeyboardMarkup(keyboard)


def download_quality_keyboard(qualities: list):
    keyboard = []
    for q in qualities:
        keyboard.append([InlineKeyboardButton(q['label'], callback_data=f"dl_quality:{q['format_id']}")])
    keyboard.append([InlineKeyboardButton("🔙 Cancel", callback_data='back_main')])
    return InlineKeyboardMarkup(keyboard)


def back_button(callback_data='back_main'):
    return InlineKeyboardMarkup([[InlineKeyboardButton("🔙 Back", callback_data=callback_data)]])
