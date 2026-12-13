from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import OCRRequestViewSet

router = DefaultRouter()
router.register(r'requests', OCRRequestViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
