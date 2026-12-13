from rest_framework import serializers
from .models import CreditPackage, SubscriptionPlan, DiscountCode, Transaction


class CreditPackageSerializer(serializers.ModelSerializer):
    class Meta:
        model = CreditPackage
        fields = ['id', 'name', 'credits', 'price', 'currency']
        read_only_fields = ['id']


class SubscriptionPlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = SubscriptionPlan
        fields = ['id', 'name', 'duration', 'price', 'currency', 'daily_requests', 'credits_monthly']
        read_only_fields = ['id']


class DiscountCodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = DiscountCode
        fields = ['id', 'code', 'discount_percent', 'max_uses', 'used_count', 'is_active', 'valid_from', 'valid_until']
        read_only_fields = ['id', 'used_count']


class TransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = [
            'id', 'transaction_type', 'amount', 'currency', 'status', 'description',
            'zarinpal_ref_id', 'credits_purchased', 'created_at', 'completed_at',
        ]
        read_only_fields = ['id', 'status', 'zarinpal_ref_id', 'created_at', 'completed_at']


class PurchaseCreditSerializer(serializers.Serializer):
    package_id = serializers.IntegerField()
    discount_code = serializers.CharField(max_length=50, required=False, allow_blank=True)


class PurchaseSubscriptionSerializer(serializers.Serializer):
    plan_id = serializers.IntegerField()
    discount_code = serializers.CharField(max_length=50, required=False, allow_blank=True)


class VerifyPaymentSerializer(serializers.Serializer):
    authority = serializers.CharField()
    transaction_id = serializers.IntegerField()
