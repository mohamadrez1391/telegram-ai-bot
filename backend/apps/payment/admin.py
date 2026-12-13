from django.contrib import admin
from .models import CreditPackage, SubscriptionPlan, DiscountCode, Transaction


@admin.register(CreditPackage)
class CreditPackageAdmin(admin.ModelAdmin):
    list_display = ['name', 'credits', 'price', 'currency', 'is_active']
    list_filter = ['is_active', 'currency']


@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = ['name', 'duration', 'price', 'currency', 'daily_requests', 'is_active']
    list_filter = ['duration', 'is_active']


@admin.register(DiscountCode)
class DiscountCodeAdmin(admin.ModelAdmin):
    list_display = ['code', 'discount_percent', 'used_count', 'max_uses', 'is_active', 'valid_from', 'valid_until']
    list_filter = ['is_active']
    search_fields = ['code']


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['user', 'transaction_type', 'amount', 'currency', 'status', 'created_at']
    list_filter = ['transaction_type', 'status', 'currency']
    search_fields = ['user__username', 'zarinpal_ref_id']
    raw_id_fields = ['user', 'discount_code', 'subscription_plan']
    readonly_fields = ['created_at']
