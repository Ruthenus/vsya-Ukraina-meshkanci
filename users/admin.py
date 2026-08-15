"""Адмінка користувачів.

https://docs.djangoproject.com/en/5.0/ref/contrib/admin/
https://docs.djangoproject.com/en/5.0/topics/auth/customizing/#custom-users-and-django-contrib-admin
"""
from django.contrib import admin
from django.contrib.auth.admin import (
    UserAdmin as BaseUserAdmin,
)
from .models import User


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Адмін-клас для моделі User."""

    list_display = (
        "username",
        "email",
        "postal_code",
        "city",
        "street",
        "building",
        "apartment",
        "corpus",
        "is_address_verified",
        "is_building_moderator",
        "is_staff",
    )
    list_filter = (
        "is_address_verified",
        "is_building_moderator",
        "is_staff",
        "is_superuser",
        "postal_code",
        "city",
    )
    search_fields = (
        "username",
        "email",
        "street",
        "building",
        "postal_code",
    )
    ordering = (
        "postal_code",
        "street",
        "building",
    )

    fieldsets = BaseUserAdmin.fieldsets + (
        (
            "Адреса",
            {
                "fields": (
                    "postal_code",
                    "city",
                    "street",
                    "building",
                    "apartment",
                    "corpus",
                ),
            },
        ),
        (
            "Підтвердження та ролі",
            {
                "fields": (
                    "is_address_verified",
                    "verified_at",
                    "verified_by",
                    "is_building_moderator",
                    "telegram_id",
                    "bio",
                    "avatar",
                ),
            },
        ),
    )

    add_fieldsets = (
        BaseUserAdmin.add_fieldsets
        + (
            (
                "Адреса",
                {
                    "fields": (
                        "postal_code",
                        "city",
                        "street",
                        "building",
                        "apartment",
                        "corpus",
                    ),
                },
            ),
        )
    )

    readonly_fields = ("verified_at",)
