"""Tests for payment app."""
from django.test import TestCase
from django.utils import timezone
from datetime import timedelta
from apps.users.models import User
from apps.payment.models import CreditPackage, SubscriptionPlan, DiscountCode, Transaction


class PaymentModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser', password='testpass123', telegram_id=123456789, credits=100,
        )
        self.package = CreditPackage.objects.create(
            name='100 Credits', credits=100, price=10000,
        )
        self.plan = SubscriptionPlan.objects.create(
            name='Monthly', duration='monthly', price=50000, daily_requests=200,
        )

    def test_credit_package(self):
        self.assertEqual(self.package.credits, 100)
        self.assertEqual(self.package.price, 10000)

    def test_subscription_plan(self):
        self.assertEqual(self.plan.daily_requests, 200)

    def test_discount_code_valid(self):
        code = DiscountCode.objects.create(
            code='TEST20', discount_percent=20, max_uses=10,
            valid_from=timezone.now() - timedelta(days=1),
            valid_until=timezone.now() + timedelta(days=30),
        )
        self.assertTrue(code.is_valid())

    def test_discount_code_expired(self):
        code = DiscountCode.objects.create(
            code='EXPIRED', discount_percent=10, max_uses=10,
            valid_from=timezone.now() - timedelta(days=30),
            valid_until=timezone.now() - timedelta(days=1),
        )
        self.assertFalse(code.is_valid())

    def test_discount_code_max_uses(self):
        code = DiscountCode.objects.create(
            code='USED', discount_percent=10, max_uses=1, used_count=1,
            valid_from=timezone.now() - timedelta(days=1),
            valid_until=timezone.now() + timedelta(days=30),
        )
        self.assertFalse(code.is_valid())
