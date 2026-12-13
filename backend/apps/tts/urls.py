from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TTSVoiceViewSet, TTSRequestViewSet

router = DefaultRouter()
router.register(r'voices', TTSVoiceViewSet)
router.register(r'requests', TTSRequestViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
