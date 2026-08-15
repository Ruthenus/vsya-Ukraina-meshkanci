"""Серіалізатори чату будинку.

https://www.django-rest-framework.org/api-guide/serializers/
"""
from rest_framework import serializers
from .models import BuildingMessage
from users.serializers import UserSerializer


class BuildingMessageSerializer(
    serializers.ModelSerializer,
):
    author = UserSerializer(read_only=True)
    reply_to_preview = (
        serializers.SerializerMethodField()
    )

    class Meta:
        model = BuildingMessage
        fields = [
            "id", "author", "text",
            "building_key", "created_at",
            "reply_to", "reply_to_preview",
        ]
        read_only_fields = [
            "author", "building_key",
            "created_at",
        ]

    def get_reply_to_preview(self, obj):
        if obj.reply_to:
            return {
                "id": obj.reply_to.id,
                "author": (
                    obj.reply_to.author.username
                ),
                "text": obj.reply_to.text[:80],
            }
        return None
