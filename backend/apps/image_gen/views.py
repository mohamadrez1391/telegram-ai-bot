import asyncio
import logging

from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.conf import settings

from .models import ImageGenerationTask
from .serializers import ImageGenerationTaskSerializer, GenerateImageSerializer

logger = logging.getLogger('apps.image_gen')


class ImageGenerationTaskViewSet(viewsets.ModelViewSet):
    serializer_class = ImageGenerationTaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return ImageGenerationTask.objects.filter(user=self.request.user)

    @action(detail=False, methods=['post'])
    def generate(self, request):
        serializer = GenerateImageSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        user = request.user
        if not user.can_make_request():
            return Response(
                {'error': 'Daily request limit reached'},
                status=status.HTTP_429_TOO_MANY_REQUESTS,
            )

        task = ImageGenerationTask.objects.create(
            user=user, prompt=data['prompt'], negative_prompt=data.get('negative_prompt', ''),
            model=data['model'], size=data['size'], style=data.get('style', ''),
            status='processing',
        )

        try:
            model = data['model']

            if model.startswith('dall-e'):
                result = self._generate_openai(task)
            elif model in ('stable-diffusion', 'sdxl'):
                result = self._generate_stability(task)
            else:
                result = self._generate_openai(task)

            task.image_url = result.get('url', '')
            task.revised_prompt = result.get('revised_prompt', '')
            task.status = 'completed'
            task.save()
            user.use_credit(2)

            return Response(ImageGenerationTaskSerializer(task).data)

        except Exception as e:
            logger.error(f'Image generation failed: {e}')
            task.status = 'failed'
            task.error_message = str(e)
            task.save()
            return Response(
                {'error': f'Generation failed: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

    def _generate_openai(self, task):
        import httpx
        response = httpx.post(
            'https://api.openai.com/v1/images/generations',
            headers={'Authorization': f'Bearer {settings.OPENAI_API_KEY}', 'Content-Type': 'application/json'},
            json={
                'model': task.model,
                'prompt': task.prompt,
                'n': 1,
                'size': task.size,
            },
            timeout=120.0,
        )
        response.raise_for_status()
        data = response.json()
        return {
            'url': data['data'][0]['url'],
            'revised_prompt': data['data'][0].get('revised_prompt', ''),
        }

    def _generate_stability(self, task):
        import httpx
        response = httpx.post(
            'https://api.stability.ai/v1/generation/stable-diffusion-xl-1024-v1-0/text-to-image',
            headers={
                'Authorization': f'Bearer {settings.STABILITY_API_KEY}',
                'Content-Type': 'application/json',
                'Accept': 'application/json',
            },
            json={
                'text_prompts': [
                    {'text': task.prompt, 'weight': 1},
                    {'text': task.negative_prompt or '', 'weight': -1},
                ],
                'cfg_scale': 7,
                'width': 1024,
                'height': 1024,
                'samples': 1,
            },
            timeout=120.0,
        )
        response.raise_for_status()
        data = response.json()
        import base64
        image_data = base64.b64decode(data['artifacts'][0]['base64'])
        task.image_file.save(f'{task.id}.png', image_data, save=False)
        return {'url': task.image_file.url if task.image_file else ''}
