"""Модель жителя (кастомний User).

Кастомний користувач через AbstractUser:
https://docs.djangoproject.com/en/5.0/topics/auth/customizing/#substituting-a-custom-user-model

Поля моделі:
https://docs.djangoproject.com/en/5.0/ref/models/fields/

Індекси:
https://docs.djangoproject.com/en/5.0/ref/models/indexes/
"""
from django.contrib.auth.models import (
    AbstractUser,
)
from django.db import models


class User(AbstractUser):
    """Житель, привʼязаний до адреси.

    Пошук по всій країні під шляхом
    https://nomer.org/allUkraine
    """

    postal_code = models.CharField(
        "Поштовий індекс",
        max_length=10,
        db_index=True,
    )
    city = models.CharField(
        "Місто",
        max_length=100,
    )
    street = models.CharField(
        "Вулиця",
        max_length=150,
    )
    building = models.CharField(
        "Будинок",
        max_length=20,
    )
    apartment = models.CharField(
        "Квартира",
        max_length=20,
        blank=True,
    )
    # Корпус будинку (напр. "А", "2", "Б")
    # замість поверху — типово для ЖК України
    corpus = models.CharField(
        "Корпус",
        max_length=20,
        blank=True,
    )

    bio = models.TextField(
        "Про себе",
        blank=True,
    )
    avatar = models.ImageField(
        upload_to="avatars/",
        blank=True,
        null=True,
    )

    is_address_verified = models.BooleanField(
        "Адреса підтверджена",
        default=False,
    )
    verified_at = models.DateTimeField(
        "Дата підтвердження",
        null=True,
        blank=True,
    )
    verified_by = models.ForeignKey(
        "self",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="verified_users",
        verbose_name="Підтвердив",
    )

    is_building_moderator = (
        models.BooleanField(
            "Модератор будинку",
            default=False,
            help_text=(
                "Може підтверджувати адреси "
                "мешканців свого будинку"
            ),
        )
    )

    telegram_id = models.BigIntegerField(
        "Telegram ID",
        null=True,
        blank=True,
        unique=True,
    )

    class Meta:
        verbose_name = "Житель"
        verbose_name_plural = "Жителі"
        indexes = [
            models.Index(
                fields=[
                    "postal_code",
                    "city",
                    "street",
                    "building",
                ],
            ),
        ]

    def __str__(self):
        return (
            f"{self.username} — "
            f"{self.full_address}"
        )

    @property
    def full_address(self) -> str:
        """Повна адреса одним рядком."""
        parts = [
            self.postal_code,
            self.city,
            self.street,
            f"буд. {self.building}",
        ]
        if self.corpus:
            parts.append(
                f"корп. {self.corpus}"
            )
        if self.apartment:
            parts.append(
                f"кв. {self.apartment}"
            )
        return ", ".join(parts)

    @property
    def building_key(self) -> str:
        """Стабільний ключ одного будинку.

        Формат: індекс|місто|вулиця|будинок
        (у нижньому регістрі).
        """
        return (
            f"{self.postal_code}|"
            f"{self.city}|"
            f"{self.street}|"
            f"{self.building}"
        ).lower()

    def can_verify_user(
        self,
        target_user: "User",
    ) -> bool:
        """Чи може цей юзер підтвердити
        адресу іншого жителя.
        """
        if self.is_superuser or self.is_staff:
            return True
        if not self.is_building_moderator:
            return False
        if not self.is_address_verified:
            return False
        return (
            self.building_key
            == target_user.building_key
        )
