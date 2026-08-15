"""Адмінка чату.

https://docs.djangoproject.com/en/5.0/ref/contrib/admin/
"""
from django.contrib import admin
from .models import BuildingMessage


@admin.register(BuildingMessage)
class BuildingMessageAdmin(admin.ModelAdmin):
    list_display = (
        "id", "author", "text_short",
        "building_key", "created_at",
    )
    list_filter = ("building_key", "created_at")
    search_fields = (
        "text", "author__username",
    )

    def text_short(self, obj):
        return obj.text[:60]

    text_short.short_description = "Повідомлення"
