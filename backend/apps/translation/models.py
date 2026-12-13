from django.db import models
from django.conf import settings


class TranslationRequest(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='translation_requests')
    text = models.TextField()
    source_language = models.CharField(max_length=10, default='auto')
    target_language = models.CharField(max_length=10)
    translated_text = models.TextField(blank=True, default='')
    provider = models.CharField(max_length=50, default='google')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.source_language} → {self.target_language}: {self.text[:50]}"
