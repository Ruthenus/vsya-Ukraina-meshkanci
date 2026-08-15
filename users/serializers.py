"""Серіалізатори користувачів.

Серіалізатори DRF:
https://www.django-rest-framework.org/api-guide/serializers/

ModelSerializer:
https://www.django-rest-framework.org/api-guide/serializers/#modelserializer
"""
from rest_framework import serializers
from django.contrib.auth import get_user_model

User = get_user_model()


class UserSerializer(
    serializers.ModelSerializer,
):
    """Публічне представлення жителя."""

    full_address = serializers.ReadOnlyField()
    building_key = serializers.ReadOnlyField()

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "patronymic",
            "last_name",
            "birth_date",
            "postal_code",
            "region",
            "city",
            "street",
            "building",
            "apartment",
            "corpus",
            "bio",
            "avatar",
            "full_address",
            "building_key",
            "is_address_verified",
            "is_building_moderator",
            "date_joined",
            "telegram_id",
        ]
        read_only_fields = [
            "id",
            "date_joined",
            "is_address_verified",
            "is_building_moderator",
            "building_key",
            "full_address",
        ]


class RegisterSerializer(
    serializers.ModelSerializer,
):
    """Реєстрація з полями адреси.

    create_user хешує пароль:
    https://docs.djangoproject.com/en/5.0/ref/contrib/auth/#django.contrib.auth.models.UserManager.create_user
    """

    password = serializers.CharField(
        write_only=True,
        min_length=8,
    )

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "password",
            "postal_code",
            "region",
            "city",
            "street",
            "building",
            "apartment",
            "corpus",
            "first_name",
            "last_name",
        ]

    def create(self, validated_data):
        """Створити користувача з хешем пароля."""
        user = User.objects.create_user(
            **validated_data
        )
        return user


class AddressVerificationSerializer(
    serializers.Serializer,
):
    """Запит на підтвердження адреси."""

    user_id = serializers.IntegerField()
    approve = serializers.BooleanField(
        default=True,
    )

    def validate_user_id(self, value):
        """Перевірити, що користувач існує."""
        try:
            User.objects.get(pk=value)
        except User.DoesNotExist:
            raise serializers.ValidationError(
                "Користувача не знайдено"
            )
        return value



class LinkTelegramSerializer(
    serializers.Serializer,
):
    """Привʼязка Telegram ID до акаунта."""

    telegram_id = serializers.IntegerField(
        min_value=1,
    )
