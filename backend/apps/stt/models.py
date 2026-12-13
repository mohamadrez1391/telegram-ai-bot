from django.db import models
from django.conf import settings


class STTRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    MODEL_CHOICES = [
        ('whisper-1', 'Whisper'),
        ('gemini', 'Gemini'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='stt_requests')
    audio_file = models.FileField(upload_to='stt/')
    model = models.CharField(max_length=50, choices=MODEL_CHOICES, default='whisper-1')
    language = models.CharField(max_length=10, blank=True, default='')
    text = models.TextField(blank=True, default='')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    error_message = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"STT {self.model}: {self.text[:50] if self.text else 'pending'}"
