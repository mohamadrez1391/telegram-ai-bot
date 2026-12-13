from django.contrib.auth.models import AbstractUser
from django.db import models
from django.utils import timezone


class User(AbstractUser):
    """Custom user model for the Telegram AI Bot."""

    ROLE_CHOICES = [
        ('user', 'User'),
        ('premium', 'Premium'),
        ('admin', 'Admin'),
    ]

    telegram_id = models.BigIntegerField(unique=True, null=True, blank=True, db_index=True)
    telegram_username = models.CharField(max_length=255, blank=True, default='')
    telegram_first_name = models.CharField(max_length=255, blank=True, default='')
    telegram_last_name = models.CharField(max_length=255, blank=True, default='')
    telegram_photo_url = models.URLField(blank=True, default='')

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='user')
    credits = models.PositiveIntegerField(default=100)
    daily_requests = models.PositiveIntegerField(default=0)
    daily_requests_limit = models.PositiveIntegerField(default=50)
    last_request_date = models.DateField(null=True, blank=True)

    is_subscribed = models.BooleanField(default=False)
    subscription_end = models.DateTimeField(null=True, blank=True)
    subscription_type = models.CharField(
        max_length=20,
        choices=[('free', 'Free'), ('monthly', 'Monthly'), ('yearly', 'Yearly')],
        default='free',
    )

    preferred_ai_model = models.CharField(max_length=100, default='gpt-4o-mini')
    preferred_language = models.CharField(max_length=10, default='en')
    system_prompt = models.TextField(blank=True, default='')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        return f"{self.username} ({self.telegram_id})"

    def can_make_request(self) -> bool:
        today = timezone.now().date()
        if self.last_request_date != today:
            self.daily_requests = 0
            self.last_request_date = today
            self.save(update_fields=['daily_requests', 'last_request_date'])
        if self.is_subscribed or self.role == 'admin':
            return True
        return self.daily_requests < self.daily_requests_limit

    def use_credit(self, amount: int = 1) -> bool:
        if self.credits >= amount:
            self.credits -= amount
            self.save(update_fields=['credits'])
            self.daily_requests += 1
            self.last_request_date = timezone.now().date()
            self.save(update_fields=['daily_requests', 'last_request_date'])
            return True
        return False

    def add_credits(self, amount: int) -> None:
        self.credits += amount
        self.save(update_fields=['credits'])

    def activate_subscription(self, subscription_type: str, duration_days: int) -> None:
        self.is_subscribed = True
        self.subscription_type = subscription_type
        now = timezone.now()
        if self.subscription_end and self.subscription_end > now:
            self.subscription_end += timezone.timedelta(days=duration_days)
        else:
            self.subscription_end = now + timezone.timedelta(days=duration_days)
        self.save(update_fields=['is_subscribed', 'subscription_type', 'subscription_end'])

    @classmethod
    def get_or_create_from_telegram(cls, telegram_data: dict) -> 'User':
        user, created = cls.objects.get_or_create(
            telegram_id=telegram_data['id'],
            defaults={
                'username': telegram_data.get('username', f"tg_{telegram_data['id']}"),
                'telegram_username': telegram_data.get('username', ''),
                'telegram_first_name': telegram_data.get('first_name', ''),
                'telegram_last_name': telegram_data.get('last_name', ''),
                'telegram_photo_url': telegram_data.get('photo_url', ''),
            },
        )
        return user


class UserActivity(models.Model):
    """Track user activity for analytics."""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activities')
    action = models.CharField(max_length=100)
    details = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'action']),
            models.Index(fields=['created_at']),
        ]

    def __str__(self):
        return f"{self.user.username}: {self.action}"
