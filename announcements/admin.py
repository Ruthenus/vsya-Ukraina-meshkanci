"""Адмінка оголошень.

https://docs.djangoproject.com/en/5.0/ref/contrib/admin/
"""
from django.contrib import admin
from .models import Announcement


@admin.register(Announcement)
class AnnouncementAdmin(admin.ModelAdmin):
    list_display = (
        "id", "title", "announcement_type",
        "author", "price", "is_active",
        "building_key", "created_at",
    )
    list_filter = (
        "announcement_type", "is_active",
        "postal_code", "created_at",
    )
    search_fields = (
        "title", "text",
        "author__username", "building_key",
    )
    list_editable = ("is_active",)
