"""Серіалізатори приватних повідомлень.

https://www.django-rest-framework.org/api-guide/serializers/
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import DirectMessage
from users.serializers import UserSerializer

User = get_user_model()


class DirectMessageSerializer(
    serializers.ModelSerializer,
):
    sender = UserSerializer(read_only=True)
    recipient = UserSerializer(read_only=True)
    recipient_id = serializers.IntegerField(
        write_only=True,
    )

    class Meta:
        model = DirectMessage
        fields = [
            "id", "sender", "recipient",
            "recipient_id", "text",
            "is_read", "created_at",
        ]
        read_only_fields = [
            "id", "sender", "recipient",
            "is_read", "created_at",
        ]

    def validate_recipient_id(self, value):
        try:
            user = User.objects.get(pk=value)
        except User.DoesNotExist:
            raise serializers.ValidationError(
                "Користувача не знайдено"
            )
        request = self.context.get("request")
        if request and user == request.user:
            raise serializers.ValidationError(
                "Не можна писати собі"
            )
        return value

    def create(self, validated_data):
        recipient_id = validated_data.pop(
            "recipient_id"
        )
        recipient = User.objects.get(
            pk=recipient_id
        )
        return DirectMessage.objects.create(
            sender=self.context["request"].user,
            recipient=recipient,
            **validated_data,
        )
