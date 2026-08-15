"""Адмінка постів.

https://docs.djangoproject.com/en/5.0/ref/contrib/admin/
"""
from django.contrib import admin
from .models import Post, Comment, Like


class CommentInline(admin.TabularInline):
    model = Comment
    extra = 0
    readonly_fields = ("author", "created_at")


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    list_display = (
        "id", "author", "text_short",
        "building_key", "created_at",
    )
    list_filter = ("postal_code", "created_at")
    search_fields = (
        "text", "author__username",
        "building_key",
    )
    inlines = [CommentInline]

    def text_short(self, obj):
        return obj.text[:60]

    text_short.short_description = "Текст"


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = (
        "post", "user", "created_at",
    )
    list_filter = ("created_at",)
