"""Tests for users app."""
import pytest
from django.test import TestCase
from apps.users.models import User


class UserModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser', password='testpass123',
            email='test@example.com', telegram_id=123456789,
            credits=100, daily_requests_limit=50,
        )

    def test_user_creation(self):
        self.assertEqual(self.user.username, 'testuser')
        self.assertEqual(self.user.telegram_id, 123456789)
        self.assertEqual(self.user.credits, 100)

    def test_can_make_request(self):
        self.assertTrue(self.user.can_make_request())
        self.user.daily_requests = 50
        self.user.save()
        self.assertFalse(self.user.can_make_request())

    def test_use_credit(self):
        self.assertTrue(self.user.use_credit(10))
        self.assertEqual(self.user.credits, 90)

    def test_use_credit_insufficient(self):
        self.assertFalse(self.user.use_credit(200))
        self.assertEqual(self.user.credits, 100)

    def test_add_credits(self):
        self.user.add_credits(50)
        self.assertEqual(self.user.credits, 150)

    def test_get_or_create_from_telegram(self):
        user = User.get_or_create_from_telegram({
            'id': 999, 'username': 'newuser', 'first_name': 'New', 'last_name': 'User',
        })
        self.assertEqual(user.telegram_id, 999)
        self.assertEqual(user.username, 'newuser')

    def test_activate_subscription(self):
        self.user.activate_subscription('monthly', 30)
        self.assertTrue(self.user.is_subscribed)
        self.assertEqual(self.user.subscription_type, 'monthly')
        self.assertIsNotNone(self.user.subscription_end)
