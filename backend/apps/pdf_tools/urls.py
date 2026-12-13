from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PDFTaskViewSet

router = DefaultRouter()
router.register(r'tasks', PDFTaskViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
