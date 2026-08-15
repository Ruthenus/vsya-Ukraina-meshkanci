"""ViewSet чату будинку (REST + polling).

https://www.django-rest-framework.org/api-guide/viewsets/
"""
from rest_framework import viewsets, permissions
from rest_framework.response import Response
from drf_spectacular.utils import (
    extend_schema, extend_schema_view,
    OpenApiParameter,
)
from .models import BuildingMessage
from .serializers import BuildingMessageSerializer


class IsAuthorOrReadOnly(
    permissions.BasePermission,
):
    def has_object_permission(
        self, request, view, obj
    ):
        if request.method in permissions.SAFE_METHODS:
            return True
        return obj.author == request.user


@extend_schema_view(
    list=extend_schema(
        summary="Повідомлення чату будинку",
        parameters=[
            OpenApiParameter(
                name="after_id",
                description=(
                    "Повідомлення новіші за id"
                ),
                required=False, type=int,
            ),
        ],
    ),
    create=extend_schema(
        summary="Надіслати в чат будинку"
    ),
)
class BuildingMessageViewSet(
    viewsets.ModelViewSet,
):
    """Чат лише свого building_key."""

    serializer_class = BuildingMessageSerializer
    permission_classes = [
        permissions.IsAuthenticated,
        IsAuthorOrReadOnly,
    ]
    http_method_names = [
        "get", "post", "delete",
        "head", "options",
    ]

    def get_queryset(self):
        user = self.request.user
        qs = BuildingMessage.objects.filter(
            building_key=user.building_key
        )
        after_id = self.request.query_params.get(
            "after_id"
        )
        if after_id:
            try:
                qs = qs.filter(
                    id__gt=int(after_id)
                )
            except (ValueError, TypeError):
                pass
        return qs.order_by("created_at")

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(
            self.get_queryset()
        )
        limit = int(
            request.query_params.get("limit", 50)
        )
        queryset = list(
            queryset.reverse()[:limit]
        )
        queryset.reverse()
        serializer = self.get_serializer(
            queryset, many=True
        )
        return Response(serializer.data)
