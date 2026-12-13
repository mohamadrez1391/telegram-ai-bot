import io
import logging

from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import OCRRequest
from .serializers import OCRRequestSerializer, OCRProcessSerializer

logger = logging.getLogger('apps.ocr')


class OCRRequestViewSet(viewsets.ModelViewSet):
    serializer_class = OCRRequestSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return OCRRequest.objects.filter(user=self.request.user)

    @action(detail=False, methods=['post'])
    def process(self, request):
        serializer = OCRProcessSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        image_file = request.FILES.get('image')
        if not image_file:
            return Response({'error': 'image file is required'}, status=status.HTTP_400_BAD_REQUEST)

        user = request.user
        if not user.can_make_request():
            return Response({'error': 'Daily request limit reached'}, status=status.HTTP_429_TOO_MANY_REQUESTS)

        ocr_request = OCRRequest.objects.create(
            user=user, image=image_file, language=data['language'],
            include_tables=data.get('include_tables', False), status='processing',
        )

        try:
            import pytesseract
            from PIL import Image

            img = Image.open(ocr_request.image)
            lang = data['language']

            if data.get('include_tables'):
                try:
                    import cv2
                    import numpy as np
                    img_array = np.array(img)
                    gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
                    _, binary = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
                    img = Image.fromarray(binary)
                except ImportError:
                    pass

            text = pytesseract.image_to_string(img, lang=lang)

            ocr_request.extracted_text = text.strip()
            ocr_request.status = 'completed'
            ocr_request.save(update_fields=['extracted_text', 'status'])
            user.use_credit(1)

            return Response(OCRRequestSerializer(ocr_request).data)

        except Exception as e:
            logger.error(f'OCR failed: {e}')
            ocr_request.status = 'failed'
            ocr_request.error_message = str(e)
            ocr_request.save(update_fields=['status', 'error_message'])
            return Response({'error': f'OCR failed: {str(e)}'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
