from django.db import models
from django.conf import settings


class TTSVoice(models.Model):
    name = models.CharField(max_length=100)
    voice_id = models.CharField(max_length=100)
    language = models.CharField(max_length=10, default='en')
    provider = models.CharField(max_length=50, default='edge-tts')
    gender = models.CharField(max_length=20, blank=True, default='')
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['language', 'name']

    def __str__(self):
        return f"{self.name} ({self.language})"


class TTSRequest(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='tts_requests')
    text = models.TextField()
    voice = models.ForeignKey(TTSVoice, on_delete=models.SET_NULL, null=True)
    language = models.CharField(max_length=10, default='en')
    audio_url = models.URLField(blank=True, default='')
    audio_file = models.FileField(upload_to='tts/', blank=True)
    duration = models.FloatField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username}: {self.text[:50]}"
