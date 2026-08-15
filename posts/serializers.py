"""Серіалізатори постів.

https://www.django-rest-framework.org/api-guide/serializers/
"""
from rest_framework import serializers
from .models import Post, Comment
from users.serializers import UserSerializer


class CommentSerializer(
    serializers.ModelSerializer,
):
    """Серіалізатор коментаря."""

    author = UserSerializer(read_only=True)

    class Meta:
        model = Comment
        fields = [
            "id", "author", "text", "created_at",
        ]
        read_only_fields = [
            "id", "author", "created_at",
        ]


class PostSerializer(
    serializers.ModelSerializer,
):
    """Пост із вкладеними коментарями."""

    author = UserSerializer(read_only=True)
    comments = CommentSerializer(
        many=True, read_only=True,
    )
    likes_count = (
        serializers.SerializerMethodField()
    )
    is_liked = (
        serializers.SerializerMethodField()
    )

    class Meta:
        model = Post
        fields = [
            "id", "author", "text",
            "created_at", "updated_at",
            "building_key", "postal_code",
            "comments", "likes_count",
            "is_liked",
        ]
        read_only_fields = [
            "building_key", "postal_code",
            "author",
        ]

    def get_likes_count(self, obj):
        return obj.likes.count()

    def get_is_liked(self, obj):
        request = self.context.get("request")
        if (
            request
            and request.user.is_authenticated
        ):
            return obj.likes.filter(
                user=request.user
            ).exists()
        return False
