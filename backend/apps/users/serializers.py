from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, UserActivity


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'telegram_id', 'telegram_username',
            'telegram_first_name', 'telegram_last_name', 'role', 'credits',
            'daily_requests', 'daily_requests_limit', 'is_subscribed',
            'subscription_type', 'subscription_end', 'preferred_ai_model',
            'preferred_language', 'system_prompt', 'created_at',
        ]
        read_only_fields = ['id', 'telegram_id', 'role', 'credits', 'daily_requests', 'created_at']


class UserRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)


class UserLoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()

    def validate(self, data):
        user = authenticate(username=data['username'], password=data['password'])
        if not user:
            raise serializers.ValidationError('Invalid credentials')
        if not user.is_active:
            raise serializers.ValidationError('Account is disabled')
        data['user'] = user
        return data


class UserActivitySerializer(serializers.ModelSerializer):
    class Meta:
        model = UserActivity
        fields = ['id', 'action', 'details', 'created_at']
        read_only_fields = ['id', 'created_at']
