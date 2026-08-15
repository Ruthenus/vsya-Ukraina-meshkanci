"""Модель повідомлень чату будинку.

https://docs.djangoproject.com/en/5.0/topics/db/models/
"""
from django.db import models
from django.conf import settings


class BuildingMessage(models.Model):
    """Спільний чат одного building_key."""

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="building_messages",
        verbose_name="Автор",
    )
    text = models.TextField(
        "Повідомлення", max_length=2000,
    )
    building_key = models.CharField(
        max_length=255, db_index=True,
    )
    created_at = models.DateTimeField(
        auto_now_add=True, db_index=True,
    )
    reply_to = models.ForeignKey(
        "self", on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name="replies",
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Повідомлення чату"
        verbose_name_plural = (
            "Повідомлення чату"
        )

    def save(self, *args, **kwargs):
        if not self.building_key and self.author_id:
            self.building_key = (
                self.author.building_key
            )
        super().save(*args, **kwargs)

    def __str__(self):
        return (
            f"{self.author.username}: "
            f"{self.text[:40]}"
        )
