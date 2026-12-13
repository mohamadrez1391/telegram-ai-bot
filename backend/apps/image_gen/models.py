from django.db import models
from django.conf import settings


class ImageGenerationTask(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    MODEL_CHOICES = [
        ('dall-e-3', 'DALL-E 3'),
        ('dall-e-2', 'DALL-E 2'),
        ('stable-diffusion', 'Stable Diffusion'),
        ('sdxl', 'SDXL'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='image_tasks')
    prompt = models.TextField()
    negative_prompt = models.TextField(blank=True, default='')
    model = models.CharField(max_length=50, choices=MODEL_CHOICES, default='dall-e-3')
    size = models.CharField(max_length=20, default='1024x1024')
    style = models.CharField(max_length=50, blank=True, default='')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    image_url = models.URLField(blank=True, default='')
    image_file = models.FileField(upload_to='generated_images/', blank=True)
    revised_prompt = models.TextField(blank=True, default='')
    error_message = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.model}: {self.prompt[:50]}"
