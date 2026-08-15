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
        "last_name",
        "first_name",
        "patronymic",
        "birth_date",
        "email",
        "postal_code",
        "region",
        "city",
        "street",
        "building",
        "corpus",
        "apartment",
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
        "region",
        "city",
    )
    search_fields = (
        "username",
        "email",
        "last_name",
        "first_name",
        "patronymic",
        "city",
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
            "Особисті дані",
            {
                "fields": (
                    "patronymic",
                    "birth_date",
                ),
            },
        ),
        (
            "Адреса",
            {
                "fields": (
                    "postal_code",
                    "region",
                    "city",
                    "street",
                    "building",
                    "corpus",
                    "apartment",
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
                "Особисті дані",
                {
                    "fields": (
                        "first_name",
                        "last_name",
                        "patronymic",
                        "birth_date",
                    ),
                },
            ),
            (
                "Адреса",
                {
                    "fields": (
                        "postal_code",
                        "region",
                        "city",
                        "street",
                        "building",
                        "corpus",
                        "apartment",
                    ),
                },
            ),
        )
    )

    readonly_fields = ("verified_at",)
