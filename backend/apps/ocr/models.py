from django.db import models
from django.conf import settings


class OCRRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('processing', 'Processing'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='ocr_requests')
    image = models.ImageField(upload_to='ocr/')
    extracted_text = models.TextField(blank=True, default='')
    language = models.CharField(max_length=10, default='eng')
    include_tables = models.BooleanField(default=False)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    error_message = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"OCR: {self.extracted_text[:50] if self.extracted_text else 'pending'}"
