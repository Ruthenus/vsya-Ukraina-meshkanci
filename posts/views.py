"""ViewSet постів.

https://www.django-rest-framework.org/api-guide/viewsets/
https://www.django-rest-framework.org/api-guide/permissions/
https://drf-spectacular.readthedocs.io/en/latest/
"""
from rest_framework import (
    viewsets, permissions, status,
)
from rest_framework.decorators import action
from rest_framework.response import Response
from drf_spectacular.utils import (
    extend_schema, extend_schema_view,
    OpenApiParameter,
)
from .models import Post, Like
from .serializers import (
    PostSerializer, CommentSerializer,
)


class IsAuthorOrReadOnly(
    permissions.BasePermission,
):
    """Редагувати може лише автор."""

    def has_object_permission(
        self, request, view, obj
    ):
        if request.method in (
            permissions.SAFE_METHODS
        ):
            return True
        return obj.author == request.user


@extend_schema_view(
    list=extend_schema(
        summary="Стрічка постів",
        parameters=[
            OpenApiParameter(
                name="scope",
                description=(
                    "building | index | street"
                ),
                required=False, type=str,
                default="building",
            ),
        ],
    ),
    create=extend_schema(summary="Створити пост"),
    retrieve=extend_schema(summary="Деталі поста"),
    destroy=extend_schema(summary="Видалити пост"),
)
class PostViewSet(viewsets.ModelViewSet):
    """CRUD постів + лайк / коментар."""

    serializer_class = PostSerializer
    permission_classes = [
        permissions.IsAuthenticated,
        IsAuthorOrReadOnly,
    ]

    def get_queryset(self):
        user = self.request.user
        scope = self.request.query_params.get(
            "scope", "building"
        )
        if scope == "building":
            return Post.objects.filter(
                building_key=user.building_key
            )
        if scope == "index":
            return Post.objects.filter(
                postal_code=user.postal_code
            )
        if scope == "street":
            return Post.objects.filter(
                postal_code=user.postal_code,
                author__street__iexact=(
                    user.street
                ),
            )
        return Post.objects.filter(
            building_key=user.building_key
        )

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    @extend_schema(summary="Лайк / анлайк")
    @action(detail=True, methods=["post"])
    def like(self, request, pk=None):
        post = self.get_object()
        like, created = (
            Like.objects.get_or_create(
                post=post, user=request.user,
            )
        )
        if not created:
            like.delete()
            return Response(
                {"status": "unliked"}
            )
        return Response({"status": "liked"})

    @extend_schema(
        summary="Додати коментар",
        request=CommentSerializer,
    )
    @action(detail=True, methods=["post"])
    def comment(self, request, pk=None):
        post = self.get_object()
        serializer = CommentSerializer(
            data=request.data
        )
        if serializer.is_valid():
            serializer.save(
                post=post,
                author=request.user,
            )
            return Response(
                serializer.data,
                status=status.HTTP_201_CREATED,
            )
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST,
        )
