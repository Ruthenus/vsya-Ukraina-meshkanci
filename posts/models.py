"""Моделі постів, коментарів і лайків.

https://docs.djangoproject.com/en/5.0/topics/db/models/
"""
from django.db import models
from django.conf import settings


class Post(models.Model):
    """Пост у стрічці будинку / індексу."""

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="posts",
        verbose_name="Автор",
    )
    text = models.TextField("Текст")
    created_at = models.DateTimeField(
        auto_now_add=True,
    )
    updated_at = models.DateTimeField(
        auto_now=True,
    )
    building_key = models.CharField(
        max_length=255,
        db_index=True,
    )
    postal_code = models.CharField(
        max_length=10,
        db_index=True,
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Пост"
        verbose_name_plural = "Пости"

    def save(self, *args, **kwargs):
        if (
            not self.building_key
            and self.author_id
        ):
            self.building_key = (
                self.author.building_key
            )
            self.postal_code = (
                self.author.postal_code
            )
        super().save(*args, **kwargs)

    def __str__(self):
        return (
            f"{self.author.username}: "
            f"{self.text[:50]}"
        )


class Comment(models.Model):
    """Коментар до поста."""

    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name="comments",
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
    )
    text = models.TextField()
    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        ordering = ["created_at"]
        verbose_name = "Коментар"
        verbose_name_plural = "Коментарі"

    def __str__(self):
        return (
            f"{self.author.username}: "
            f"{self.text[:40]}"
        )


class Like(models.Model):
    """Унікальний лайк на пост від юзера."""

    post = models.ForeignKey(
        Post,
        on_delete=models.CASCADE,
        related_name="likes",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
    )

    class Meta:
        unique_together = ("post", "user")
        verbose_name = "Лайк"
        verbose_name_plural = "Лайки"
