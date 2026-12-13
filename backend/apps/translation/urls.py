from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TranslationRequestViewSet

router = DefaultRouter()
router.register(r'requests', TranslationRequestViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
