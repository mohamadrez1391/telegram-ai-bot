from django.db import models
from django.conf import settings


class DownloadTask(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    SOURCE_CHOICES = [
        ('youtube', 'YouTube'),
        ('instagram', 'Instagram'),
        ('tiktok', 'TikTok'),
        ('facebook', 'Facebook'),
        ('pinterest', 'Pinterest'),
        ('twitter', 'X (Twitter)'),
        ('threads', 'Threads'),
        ('other', 'Other'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='downloads')
    url = models.URLField()
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES, default='other')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    title = models.CharField(max_length=500, blank=True, default='')
    thumbnail_url = models.URLField(blank=True, default='')
    media_type = models.CharField(max_length=20, blank=True, default='')  # video, audio, image
    quality = models.CharField(max_length=50, blank=True, default='')
    file_url = models.URLField(blank=True, default='')
    file_size = models.BigIntegerField(default=0)
    duration = models.FloatField(default=0)
    error_message = models.TextField(blank=True, default='')
    progress = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.source}: {self.title or self.url[:50]}"
