"""Серіалізатори оголошень.

https://www.django-rest-framework.org/api-guide/serializers/
"""
from rest_framework import serializers
from .models import Announcement
from users.serializers import UserSerializer


class AnnouncementSerializer(
    serializers.ModelSerializer,
):
    author = UserSerializer(read_only=True)
    announcement_type_display = (
        serializers.CharField(
            source="get_announcement_type_display",
            read_only=True,
        )
    )

    class Meta:
        model = Announcement
        fields = [
            "id", "author", "title", "text",
            "announcement_type",
            "announcement_type_display",
            "price", "contact_phone", "is_active",
            "building_key", "postal_code",
            "created_at", "updated_at",
            "expires_at",
        ]
        read_only_fields = [
            "author", "building_key",
            "postal_code", "created_at",
            "updated_at",
        ]
