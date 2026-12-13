from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import ImageGenerationTaskViewSet

router = DefaultRouter()
router.register(r'tasks', ImageGenerationTaskViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
