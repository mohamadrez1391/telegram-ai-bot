from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CreditPackageViewSet, SubscriptionPlanViewSet, TransactionViewSet

router = DefaultRouter()
router.register(r'packages', CreditPackageViewSet)
router.register(r'plans', SubscriptionPlanViewSet)
router.register(r'transactions', TransactionViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
