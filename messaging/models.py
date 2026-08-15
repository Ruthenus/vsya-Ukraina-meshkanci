"""Модель DirectMessage.

https://docs.djangoproject.com/en/5.0/topics/db/models/
https://docs.djangoproject.com/en/5.0/topics/db/queries/#complex-lookups-with-q
"""
from django.db import models
from django.db.models import Q
from django.conf import settings


class DirectMessage(models.Model):
    """Приватне повідомлення між двома юзерами."""

    sender = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="sent_messages",
        verbose_name="Відправник",
    )
    recipient = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="received_messages",
        verbose_name="Отримувач",
    )
    text = models.TextField(
        "Текст", max_length=2000,
    )
    is_read = models.BooleanField(
        "Прочитано", default=False,
    )
    created_at = models.DateTimeField(
        auto_now_add=True, db_index=True,
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Приватне повідомлення"
        verbose_name_plural = (
            "Приватні повідомлення"
        )
        indexes = [
            models.Index(
                fields=[
                    "sender", "recipient",
                    "-created_at",
                ],
            ),
            models.Index(
                fields=["recipient", "is_read"],
            ),
        ]

    def __str__(self):
        return (
            f"{self.sender.username} → "
            f"{self.recipient.username}: "
            f"{self.text[:40]}"
        )

    @classmethod
    def conversation_between(cls, user1, user2):
        """Усі повідомлення між двома юзерами."""
        return cls.objects.filter(
            Q(sender=user1, recipient=user2)
            | Q(sender=user2, recipient=user1)
        ).order_by("created_at")
