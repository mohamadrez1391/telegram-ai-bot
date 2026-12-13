from rest_framework import serializers
from .models import PDFTask


class PDFTaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = PDFTask
        fields = [
            'id', 'task_type', 'input_file', 'input_text', 'output_text',
            'output_file', 'status', 'error_message', 'created_at',
        ]
        read_only_fields = ['id', 'output_text', 'output_file', 'status', 'error_message', 'created_at']


class TextToPDFSerializer(serializers.Serializer):
    text = serializers.CharField(max_length=50000)
    title = serializers.CharField(max_length=255, default='Document')
    font_size = serializers.IntegerField(default=12)


class ExtractTextSerializer(serializers.Serializer):
    pass


class SummarizePDFSerializer(serializers.Serializer):
    max_length = serializers.IntegerField(default=500)
