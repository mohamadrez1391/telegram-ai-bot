from django.db import models
from django.conf import settings


class AIProvider(models.Model):
    """Configuration for AI providers."""

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(unique=True)
    base_url = models.URLField(blank=True)
    api_key_env = models.CharField(max_length=100, help_text='Environment variable name for API key')
    is_active = models.BooleanField(default=True)
    supports_vision = models.BooleanField(default=False)
    supports_streaming = models.BooleanField(default=True)
    supports_audio = models.BooleanField(default=False)
    max_tokens = models.PositiveIntegerField(default=4096)
    cost_per_1k_input = models.DecimalField(max_digits=10, decimal_places=6, default=0)
    cost_per_1k_output = models.DecimalField(max_digits=10, decimal_places=6, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class AIModel(models.Model):
    """Individual AI models within providers."""

    provider = models.ForeignKey(AIProvider, on_delete=models.CASCADE, related_name='models')
    name = models.CharField(max_length=200)
    model_id = models.CharField(max_length=200)
    display_name = models.CharField(max_length=200)
    description = models.TextField(blank=True, default='')
    is_active = models.BooleanField(default=True)
    supports_vision = models.BooleanField(default=False)
    supports_streaming = models.BooleanField(default=True)
    supports_audio = models.BooleanField(default=False)
    max_context_length = models.PositiveIntegerField(default=4096)
    max_output_tokens = models.PositiveIntegerField(default=4096)
    cost_per_1k_input = models.DecimalField(max_digits=10, decimal_places=6, default=0)
    cost_per_1k_output = models.DecimalField(max_digits=10, decimal_places=6, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['provider', 'name']
        unique_together = ['provider', 'model_id']

    def __str__(self):
        return f"{self.provider.name} - {self.display_name}"


class Conversation(models.Model):
    """A chat conversation."""

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='conversations')
    title = models.CharField(max_length=255, default='New Conversation')
    model = models.ForeignKey(AIModel, on_delete=models.SET_NULL, null=True, blank=True)
    system_prompt = models.TextField(blank=True, default='')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.user.username} - {self.title}"


class ChatMessage(models.Model):
    """Individual message in a conversation."""

    ROLE_CHOICES = [
        ('user', 'User'),
        ('assistant', 'Assistant'),
        ('system', 'System'),
    ]

    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    content = models.TextField()
    content_type = models.CharField(
        max_length=20,
        choices=[
            ('text', 'Text'),
            ('image', 'Image'),
            ('audio', 'Audio'),
            ('file', 'File'),
            ('document', 'Document'),
        ],
        default='text',
    )
    file_url = models.URLField(blank=True, default='')
    file_name = models.CharField(max_length=255, blank=True, default='')
    model_used = models.CharField(max_length=200, blank=True, default='')
    tokens_used = models.PositiveIntegerField(default=0)
    cost = models.DecimalField(max_digits=10, decimal_places=6, default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['conversation', 'created_at']),
        ]

    def __str__(self):
        return f"{self.role}: {self.content[:50]}"
