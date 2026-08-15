"""Модель оголошень.

TextChoices:
https://docs.djangoproject.com/en/5.0/ref/models/fields/#enumeration-types
"""
from django.db import models
from django.conf import settings


class Announcement(models.Model):
    """Оголошення жителя."""

    class Type(models.TextChoices):
        SALE = "sale", "Продаж"
        BUY = "buy", "Шукаю / Куплю"
        WARNING = "warning", "Попередження"
        LOST_FOUND = (
            "lost_found", "Згублено / Знайдено",
        )
        SERVICE = "service", "Послуга"
        EVENT = "event", "Подія / Збори"
        OTHER = "other", "Інше"

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="announcements",
        verbose_name="Автор",
    )
    title = models.CharField(
        "Заголовок", max_length=200,
    )
    text = models.TextField("Опис")
    announcement_type = models.CharField(
        "Тип", max_length=20,
        choices=Type.choices,
        default=Type.OTHER, db_index=True,
    )
    price = models.DecimalField(
        "Ціна (грн)", max_digits=12,
        decimal_places=2, null=True, blank=True,
    )
    contact_phone = models.CharField(
        "Телефон", max_length=20, blank=True,
    )
    is_active = models.BooleanField(
        "Активне", default=True,
    )
    building_key = models.CharField(
        max_length=255, db_index=True,
    )
    postal_code = models.CharField(
        max_length=10, db_index=True,
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
    )
    updated_at = models.DateTimeField(
        auto_now=True,
    )
    expires_at = models.DateTimeField(
        "Дійсне до", null=True, blank=True,
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Оголошення"
        verbose_name_plural = "Оголошення"

    def save(self, *args, **kwargs):
        if not self.building_key and self.author_id:
            self.building_key = (
                self.author.building_key
            )
            self.postal_code = (
                self.author.postal_code
            )
        super().save(*args, **kwargs)

    def __str__(self):
        return (
            f"[{self.get_announcement_type_display()}] "
            f"{self.title}"
        )
