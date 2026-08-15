"""Адмінка приватних повідомлень.

https://docs.djangoproject.com/en/5.0/ref/contrib/admin/
"""
from django.contrib import admin
from .models import DirectMessage


@admin.register(DirectMessage)
class DirectMessageAdmin(admin.ModelAdmin):
    list_display = (
        "id", "sender", "recipient",
        "text_short", "is_read", "created_at",
    )
    list_filter = ("is_read", "created_at")
    search_fields = (
        "text", "sender__username",
        "recipient__username",
    )
    readonly_fields = ("created_at",)

    def text_short(self, obj):
        return obj.text[:60]

    text_short.short_description = "Текст"
