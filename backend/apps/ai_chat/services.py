import os
import json
import logging
from abc import ABC, abstractmethod
from typing import AsyncGenerator, Optional
from decimal import Decimal

import httpx
from django.conf import settings

logger = logging.getLogger('apps.ai_chat')


class AIProviderService(ABC):
    """Base class for AI provider services."""

    def __init__(self, api_key: str, base_url: str = ''):
        self.api_key = api_key
        self.base_url = base_url
        self.client = httpx.AsyncClient(timeout=120.0)

    async def close(self):
        await self.client.aclose()

    @abstractmethod
    async def send_message(
        self,
        messages: list[dict],
        model: str,
        max_tokens: int = 4096,
        temperature: float = 0.7,
        **kwargs,
    ) -> dict:
        pass

    @abstractmethod
    async def stream_message(
        self,
        messages: list[dict],
        model: str,
        max_tokens: int = 4096,
        temperature: float = 0.7,
        **kwargs,
    ) -> AsyncGenerator[str, None]:
        pass

    def build_vision_content(self, text: str, file_url: str, content_type: str) -> list[dict]:
        content = []
        if content_type in ('image',):
            content.append({
                'type': 'image_url',
                'image_url': {'url': file_url},
            })
        content.append({'type': 'text', 'text': text})
        return content


class OpenAIService(AIProviderService):
    """OpenAI API service."""

    def __init__(self, api_key: str = ''):
        key = api_key or settings.OPENAI_API_KEY
        super().__init__(key, 'https://api.openai.com/v1')

    async def send_message(
        self, messages: list[dict], model: str = 'gpt-4o-mini',
        max_tokens: int = 4096, temperature: float = 0.7, **kwargs,
    ) -> dict:
        response = await self.client.post(
            f'{self.base_url}/chat/completions',
            headers={'Authorization': f'Bearer {self.api_key}', 'Content-Type': 'application/json'},
            json={'model': model, 'messages': messages, 'max_tokens': max_tokens, 'temperature': temperature},
        )
        response.raise_for_status()
        data = response.json()
        return {
            'content': data['choices'][0]['message']['content'],
            'tokens': data.get('usage', {}),
            'model': data.get('model', model),
        }

    async def stream_message(
        self, messages: list[dict], model: str = 'gpt-4o-mini',
        max_tokens: int = 4096, temperature: float = 0.7, **kwargs,
    ) -> AsyncGenerator[str, None]:
        async with self.client.stream(
            'POST',
            f'{self.base_url}/chat/completions',
            headers={'Authorization': f'Bearer {self.api_key}', 'Content-Type': 'application/json'},
            json={'model': model, 'messages': messages, 'max_tokens': max_tokens, 'temperature': temperature, 'stream': True},
        ) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if line.startswith('data: ') and line != 'data: [DONE]':
                    try:
                        data = json.loads(line[6:])
                        delta = data['choices'][0].get('delta', {})
                        if 'content' in delta:
                            yield delta['content']
                    except json.JSONDecodeError:
                        continue


class GeminiService(AIProviderService):
    """Google Gemini API service."""

    def __init__(self, api_key: str = ''):
        key = api_key or settings.GEMINI_API_KEY
        super().__init__(key, 'https://generativelanguage.googleapis.com/v1beta')

    async def send_message(
        self, messages: list[dict], model: str = 'gemini-2.0-flash',
        max_tokens: int = 4096, temperature: float = 0.7, **kwargs,
    ) -> dict:
        contents = self._convert_messages(messages)
        response = await self.client.post(
            f'{self.base_url}/models/{model}:generateContent?key={self.api_key}',
            headers={'Content-Type': 'application/json'},
            json={
                'contents': contents,
                'generationConfig': {'maxOutputTokens': max_tokens, 'temperature': temperature},
            },
        )
        response.raise_for_status()
        data = response.json()
        text = data['candidates'][0]['content']['parts'][0]['text']
        usage = data.get('usageMetadata', {})
        return {'content': text, 'tokens': usage, 'model': model}

    async def stream_message(
        self, messages: list[dict], model: str = 'gemini-2.0-flash',
        max_tokens: int = 4096, temperature: float = 0.7, **kwargs,
    ) -> AsyncGenerator[str, None]:
        contents = self._convert_messages(messages)
        async with self.client.stream(
            'POST',
            f'{self.base_url}/models/{model}:streamGenerateContent?key={self.api_key}',
            headers={'Content-Type': 'application/json'},
            json={
                'contents': contents,
                'generationConfig': {'maxOutputTokens': max_tokens, 'temperature': temperature},
            },
        ) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if line.startswith('data: '):
                    try:
                        data = json.loads(line[6:])
                        text = data['candidates'][0]['content']['parts'][0]['text']
                        yield text
                    except (json.JSONDecodeError, KeyError, IndexError):
                        continue

    def _convert_messages(self, messages: list[dict]) -> list[dict]:
        contents = []
        for msg in messages:
            role = 'user' if msg['role'] == 'user' else 'model'
            if msg['role'] == 'system':
                role = 'user'
            contents.append({'role': role, 'parts': [{'text': msg['content']}]})
        return contents


class ClaudeService(AIProviderService):
    """Anthropic Claude API service."""

    def __init__(self, api_key: str = ''):
        key = api_key or settings.ANTHROPIC_API_KEY
        super().__init__(key, 'https://api.anthropic.com/v1')

    async def send_message(
        self, messages: list[dict], model: str = 'claude-3-5-sonnet-20241022',
        max_tokens: int = 4096, temperature: float = 0.7, **kwargs,
    ) -> dict:
        system_prompt = ''
        chat_messages = []
        for msg in messages:
            if msg['role'] == 'system':
                system_prompt = msg['content']
            else:
                chat_messages.append(msg)

        body = {
            'model': model, 'messages': chat_messages,
            'max_tokens': max_tokens, 'temperature': temperature,
        }
        if system_prompt:
            body['system'] = system_prompt

        response = await self.client.post(
            f'{self.base_url}/messages',
            headers={
                'x-api-key': self.api_key,
                'anthropic-version': '2023-06-01',
                'Content-Type': 'application/json',
            },
            json=body,
        )
        response.raise_for_status()
        data = response.json()
        return {
            'content': data['content'][0]['text'],
            'tokens': data.get('usage', {}),
            'model': data.get('model', model),
        }

    async def stream_message(
        self, messages: list[dict], model: str = 'claude-3-5-sonnet-20241022',
        max_tokens: int = 4096, temperature: float = 0.7, **kwargs,
    ) -> AsyncGenerator[str, None]:
        system_prompt = ''
        chat_messages = []
        for msg in messages:
            if msg['role'] == 'system':
                system_prompt = msg['content']
            else:
                chat_messages.append(msg)

        body = {
            'model': model, 'messages': chat_messages,
            'max_tokens': max_tokens, 'temperature': temperature, 'stream': True,
        }
        if system_prompt:
            body['system'] = system_prompt

        async with self.client.stream(
            'POST', f'{self.base_url}/messages',
            headers={
                'x-api-key': self.api_key,
                'anthropic-version': '2023-06-01',
                'Content-Type': 'application/json',
            },
            json=body,
        ) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if line.startswith('data: '):
                    try:
                        data = json.loads(line[6:])
                        if data.get('type') == 'content_block_delta':
                            yield data['delta'].get('text', '')
                    except json.JSONDecodeError:
                        continue


class DeepSeekService(AIProviderService):
    """DeepSeek API service (OpenAI compatible)."""

    def __init__(self, api_key: str = ''):
        key = api_key or settings.DEEPSEEK_API_KEY
        super().__init__(key, 'https://api.deepseek.com/v1')

    async def send_message(
        self, messages: list[dict], model: str = 'deepseek-chat',
        max_tokens: int = 4096, temperature: float = 0.7, **kwargs,
    ) -> dict:
        response = await self.client.post(
            f'{self.base_url}/chat/completions',
            headers={'Authorization': f'Bearer {self.api_key}', 'Content-Type': 'application/json'},
            json={'model': model, 'messages': messages, 'max_tokens': max_tokens, 'temperature': temperature},
        )
        response.raise_for_status()
        data = response.json()
        return {
            'content': data['choices'][0]['message']['content'],
            'tokens': data.get('usage', {}),
            'model': data.get('model', model),
        }

    async def stream_message(
        self, messages: list[dict], model: str = 'deepseek-chat',
        max_tokens: int = 4096, temperature: float = 0.7, **kwargs,
    ) -> AsyncGenerator[str, None]:
        async with self.client.stream(
            'POST', f'{self.base_url}/chat/completions',
            headers={'Authorization': f'Bearer {self.api_key}', 'Content-Type': 'application/json'},
            json={'model': model, 'messages': messages, 'max_tokens': max_tokens, 'temperature': temperature, 'stream': True},
        ) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if line.startswith('data: ') and line != 'data: [DONE]':
                    try:
                        data = json.loads(line[6:])
                        delta = data['choices'][0].get('delta', {})
                        if 'content' in delta:
                            yield delta['content']
                    except json.JSONDecodeError:
                        continue


class QwenService(AIProviderService):
    """Qwen API service (OpenAI compatible)."""

    def __init__(self, api_key: str = ''):
        key = api_key or settings.QWEN_API_KEY
        super().__init__(key, 'https://dashscope.aliyuncs.com/compatible-mode/v1')

    async def send_message(
        self, messages: list[dict], model: str = 'qwen-plus',
        max_tokens: int = 4096, temperature: float = 0.7, **kwargs,
    ) -> dict:
        response = await self.client.post(
            f'{self.base_url}/chat/completions',
            headers={'Authorization': f'Bearer {self.api_key}', 'Content-Type': 'application/json'},
            json={'model': model, 'messages': messages, 'max_tokens': max_tokens, 'temperature': temperature},
        )
        response.raise_for_status()
        data = response.json()
        return {
            'content': data['choices'][0]['message']['content'],
            'tokens': data.get('usage', {}),
            'model': data.get('model', model),
        }

    async def stream_message(
        self, messages: list[dict], model: str = 'qwen-plus',
        max_tokens: int = 4096, temperature: float = 0.7, **kwargs,
    ) -> AsyncGenerator[str, None]:
        async with self.client.stream(
            'POST', f'{self.base_url}/chat/completions',
            headers={'Authorization': f'Bearer {self.api_key}', 'Content-Type': 'application/json'},
            json={'model': model, 'messages': messages, 'max_tokens': max_tokens, 'temperature': temperature, 'stream': True},
        ) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if line.startswith('data: ') and line != 'data: [DONE]':
                    try:
                        data = json.loads(line[6:])
                        delta = data['choices'][0].get('delta', {})
                        if 'content' in delta:
                            yield delta['content']
                    except json.JSONDecodeError:
                        continue


class MistralService(AIProviderService):
    """Mistral API service."""

    def __init__(self, api_key: str = ''):
        key = api_key or settings.MISTRAL_API_KEY
        super().__init__(key, 'https://api.mistral.ai/v1')

    async def send_message(
        self, messages: list[dict], model: str = 'mistral-small-latest',
        max_tokens: int = 4096, temperature: float = 0.7, **kwargs,
    ) -> dict:
        response = await self.client.post(
            f'{self.base_url}/chat/completions',
            headers={'Authorization': f'Bearer {self.api_key}', 'Content-Type': 'application/json'},
            json={'model': model, 'messages': messages, 'max_tokens': max_tokens, 'temperature': temperature},
        )
        response.raise_for_status()
        data = response.json()
        return {
            'content': data['choices'][0]['message']['content'],
            'tokens': data.get('usage', {}),
            'model': data.get('model', model),
        }

    async def stream_message(
        self, messages: list[dict], model: str = 'mistral-small-latest',
        max_tokens: int = 4096, temperature: float = 0.7, **kwargs,
    ) -> AsyncGenerator[str, None]:
        async with self.client.stream(
            'POST', f'{self.base_url}/chat/completions',
            headers={'Authorization': f'Bearer {self.api_key}', 'Content-Type': 'application/json'},
            json={'model': model, 'messages': messages, 'max_tokens': max_tokens, 'temperature': temperature, 'stream': True},
        ) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if line.startswith('data: ') and line != 'data: [DONE]':
                    try:
                        data = json.loads(line[6:])
                        delta = data['choices'][0].get('delta', {})
                        if 'content' in delta:
                            yield delta['content']
                    except json.JSONDecodeError:
                        continue


class OpenRouterService(AIProviderService):
    """OpenRouter API service (OpenAI compatible)."""

    def __init__(self, api_key: str = ''):
        key = api_key or settings.OPENROUTER_API_KEY
        super().__init__(key, settings.OPENROUTER_BASE_URL)

    async def send_message(
        self, messages: list[dict], model: str = 'openai/gpt-4o-mini',
        max_tokens: int = 4096, temperature: float = 0.7, **kwargs,
    ) -> dict:
        response = await self.client.post(
            f'{self.base_url}/chat/completions',
            headers={
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json',
                'HTTP-Referer': 'https://telegram-ai-bot.com',
                'X-Title': 'Telegram AI Bot',
            },
            json={'model': model, 'messages': messages, 'max_tokens': max_tokens, 'temperature': temperature},
        )
        response.raise_for_status()
        data = response.json()
        return {
            'content': data['choices'][0]['message']['content'],
            'tokens': data.get('usage', {}),
            'model': data.get('model', model),
        }

    async def stream_message(
        self, messages: list[dict], model: str = 'openai/gpt-4o-mini',
        max_tokens: int = 4096, temperature: float = 0.7, **kwargs,
    ) -> AsyncGenerator[str, None]:
        async with self.client.stream(
            'POST', f'{self.base_url}/chat/completions',
            headers={
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json',
                'HTTP-Referer': 'https://telegram-ai-bot.com',
                'X-Title': 'Telegram AI Bot',
            },
            json={'model': model, 'messages': messages, 'max_tokens': max_tokens, 'temperature': temperature, 'stream': True},
        ) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if line.startswith('data: ') and line != 'data: [DONE]':
                    try:
                        data = json.loads(line[6:])
                        delta = data['choices'][0].get('delta', {})
                        if 'content' in delta:
                            yield delta['content']
                    except json.JSONDecodeError:
                        continue


PROVIDER_MAP: dict[str, type[AIProviderService]] = {
    'openai': OpenAIService,
    'gemini': GeminiService,
    'claude': ClaudeService,
    'deepseek': DeepSeekService,
    'qwen': QwenService,
    'mistral': MistralService,
    'openrouter': OpenRouterService,
}


def get_provider_service(slug: str, api_key: str = '') -> AIProviderService:
    service_class = PROVIDER_MAP.get(slug)
    if not service_class:
        raise ValueError(f'Unknown provider: {slug}')
    return service_class(api_key=api_key)
