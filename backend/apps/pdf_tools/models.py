from django.db import models
from django.conf import settings


class PDFTask(models.Model):
    TYPE_CHOICES = [
        ('text_to_pdf', 'Text to PDF'),
        ('extract_text', 'Extract Text'),
        ('summarize', 'Summarize'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='pdf_tasks')
    task_type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    input_file = models.FileField(upload_to='pdf/', blank=True)
    input_text = models.TextField(blank=True, default='')
    output_text = models.TextField(blank=True, default='')
    output_file = models.FileField(upload_to='pdf/output/', blank=True)
    status = models.CharField(max_length=20, default='pending')
    error_message = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.task_type}: {self.created_at}"
