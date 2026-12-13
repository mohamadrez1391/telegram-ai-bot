from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import GenreViewSet, NovelViewSet, ChapterViewSet

router = DefaultRouter()
router.register(r'genres', GenreViewSet)
router.register(r'novels', NovelViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('novels/<int:novel_pk>/chapters/', ChapterViewSet.as_view({'get': 'list', 'post': 'create'})),
    path('novels/<int:novel_pk>/chapters/<int:pk>/', ChapterViewSet.as_view({'get': 'retrieve', 'put': 'update', 'delete': 'destroy'})),
]
