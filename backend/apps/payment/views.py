import logging
from decimal import Decimal

from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from django.conf import settings
from django.utils import timezone
from django.shortcuts import get_object_or_404

from .models import CreditPackage, SubscriptionPlan, DiscountCode, Transaction
from .serializers import (
    CreditPackageSerializer, SubscriptionPlanSerializer,
    TransactionSerializer, PurchaseCreditSerializer,
    PurchaseSubscriptionSerializer, VerifyPaymentSerializer,
)

logger = logging.getLogger('apps.payment')


class CreditPackageViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = CreditPackage.objects.filter(is_active=True)
    serializer_class = CreditPackageSerializer
    permission_classes = [permissions.AllowAny]


class SubscriptionPlanViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = SubscriptionPlan.objects.filter(is_active=True)
    serializer_class = SubscriptionPlanSerializer
    permission_classes = [permissions.AllowAny]


class TransactionViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = TransactionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Transaction.objects.filter(user=self.request.user)

    @action(detail=False, methods=['post'])
    def purchase_credits(self, request):
        serializer = PurchaseCreditSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        package = get_object_or_404(CreditPackage, pk=data['package_id'], is_active=True)
        user = request.user

        amount = package.price
        discount_code = None
        if data.get('discount_code'):
            try:
                discount_code = DiscountCode.objects.get(code=data['discount_code'])
                if discount_code.is_valid():
                    discount = amount * Decimal(str(discount_code.discount_percent)) / 100
                    amount -= discount
                else:
                    discount_code = None
            except DiscountCode.DoesNotExist:
                pass

        transaction = Transaction.objects.create(
            user=user, transaction_type='credit_purchase',
            amount=amount, description=f"Purchase {package.credits} credits",
            discount_code=discount_code, credits_purchased=package.credits,
        )

        try:
            result = self._initiate_zarinpal_payment(transaction, amount)
            transaction.zarinpal_authority = result.get('authority', '')
            transaction.save(update_fields=['zarinpal_authority'])
            return Response({
                'payment_url': f"https://sandbox.zarinpal.com/pg/StartPay/{result.get('authority', '')}",
                'transaction_id': transaction.id,
                'amount': str(amount),
            })
        except Exception as e:
            logger.error(f'Payment initiation failed: {e}')
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['post'])
    def purchase_subscription(self, request):
        serializer = PurchaseSubscriptionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        plan = get_object_or_404(SubscriptionPlan, pk=data['plan_id'], is_active=True)
        user = request.user

        amount = plan.price
        discount_code = None
        if data.get('discount_code'):
            try:
                discount_code = DiscountCode.objects.get(code=data['discount_code'])
                if discount_code.is_valid():
                    discount = amount * Decimal(str(discount_code.discount_percent)) / 100
                    amount -= discount
                else:
                    discount_code = None
            except DiscountCode.DoesNotExist:
                pass

        duration_days = 30 if plan.duration == 'monthly' else 365

        transaction = Transaction.objects.create(
            user=user, transaction_type='subscription',
            amount=amount, description=f"Subscription: {plan.name}",
            discount_code=discount_code, subscription_plan=plan,
        )

        try:
            result = self._initiate_zarinpal_payment(transaction, amount)
            transaction.zarinpal_authority = result.get('authority', '')
            transaction.save(update_fields=['zarinpal_authority'])
            return Response({
                'payment_url': f"https://sandbox.zarinpal.com/pg/StartPay/{result.get('authority', '')}",
                'transaction_id': transaction.id,
                'amount': str(amount),
            })
        except Exception as e:
            logger.error(f'Payment initiation failed: {e}')
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(detail=False, methods=['post'])
    def verify_payment(self, request):
        serializer = VerifyPaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        transaction = get_object_or_404(
            Transaction, pk=data['transaction_id'],
            user=request.user, status='pending',
        )

        try:
            result = self._verify_zarinpal_payment(transaction, data['authority'])
            if result.get('status') == 100 or result.get('status') == 101:
                transaction.status = 'completed'
                transaction.zarinpal_ref_id = str(result.get('ref_id', ''))
                transaction.completed_at = timezone.now()
                transaction.save()

                if transaction.discount_code:
                    transaction.discount_code.used_count += 1
                    transaction.discount_code.save(update_fields=['used_count'])

                if transaction.transaction_type == 'credit_purchase':
                    transaction.user.add_credits(transaction.credits_purchased)
                elif transaction.transaction_type == 'subscription' and transaction.subscription_plan:
                    duration_days = 30 if transaction.subscription_plan.duration == 'monthly' else 365
                    transaction.user.activate_subscription(
                        transaction.subscription_plan.duration, duration_days,
                    )

                return Response({'status': 'success', 'ref_id': transaction.zarinpal_ref_id})
            else:
                transaction.status = 'failed'
                transaction.save(update_fields=['status'])
                return Response({'status': 'failed'}, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            logger.error(f'Payment verification failed: {e}')
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def _initiate_zarinpal_payment(self, transaction, amount):
        import httpx
        response = httpx.post(
            'https://sandbox.zarinpal.com/pg/v4/payment/request.json',
            json={
                'merchant_id': settings.ZARINPAL_MERCHANT_ID,
                'amount': int(amount),
                'currency': 'IRT',
                'description': transaction.description,
                'callback_url': f'{settings.CORS_ALLOWED_ORIGINS[0]}/payment/verify/',
            },
            timeout=30.0,
        )
        response.raise_for_status()
        return response.json().get('data', {})

    def _verify_zarinpal_payment(self, transaction, authority):
        import httpx
        response = httpx.post(
            'https://sandbox.zarinpal.com/pg/v4/payment/verify.json',
            json={
                'merchant_id': settings.ZARINPAL_MERCHANT_ID,
                'amount': int(transaction.amount),
                'authority': authority,
            },
            timeout=30.0,
        )
        response.raise_for_status()
        return response.json().get('data', {})

    @action(detail=False, methods=['post'])
    def verify_discount(self, request):
        code = request.data.get('code', '')
        try:
            discount = DiscountCode.objects.get(code=code)
            if discount.is_valid():
                return Response({
                    'valid': True,
                    'discount_percent': discount.discount_percent,
                })
        except DiscountCode.DoesNotExist:
            pass
        return Response({'valid': False})
