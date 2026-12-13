from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/', include('apps.users.urls')),
    path('api/v1/ai/', include('apps.ai_chat.urls')),
    path('api/v1/novel/', include('apps.novel.urls')),
    path('api/v1/downloader/', include('apps.downloader.urls')),
    path('api/v1/image/', include('apps.image_gen.urls')),
    path('api/v1/tts/', include('apps.tts.urls')),
    path('api/v1/stt/', include('apps.stt.urls')),
    path('api/v1/translation/', include('apps.translation.urls')),
    path('api/v1/ocr/', include('apps.ocr.urls')),
    path('api/v1/pdf/', include('apps.pdf_tools.urls')),
    path('api/v1/payment/', include('apps.payment.urls')),
    # API Schema
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/docs/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
