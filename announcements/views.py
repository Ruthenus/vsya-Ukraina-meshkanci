"""ViewSet оголошень.

https://www.django-rest-framework.org/api-guide/viewsets/
"""
from rest_framework import viewsets, permissions
from django.utils import timezone
from django.db.models import Q
from drf_spectacular.utils import (
    extend_schema, extend_schema_view,
    OpenApiParameter,
)
from .models import Announcement
from .serializers import AnnouncementSerializer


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
        summary="Список оголошень",
        parameters=[
            OpenApiParameter(
                name="scope",
                description="building | index",
                required=False, type=str,
            ),
            OpenApiParameter(
                name="type",
                description="Тип оголошення",
                required=False, type=str,
            ),
            OpenApiParameter(
                name="active_only",
                description="Лише активні",
                required=False, type=bool,
            ),
        ],
    ),
    create=extend_schema(
        summary="Створити оголошення"
    ),
)
class AnnouncementViewSet(viewsets.ModelViewSet):
    serializer_class = AnnouncementSerializer
    permission_classes = [
        permissions.IsAuthenticated,
        IsAuthorOrReadOnly,
    ]

    def get_queryset(self):
        user = self.request.user
        scope = self.request.query_params.get(
            "scope", "building"
        )
        ann_type = self.request.query_params.get(
            "type"
        )
        active_raw = self.request.query_params.get(
            "active_only", "true"
        ).lower()
        active_only = active_raw in (
            "1", "true", "yes",
        )
        if scope == "index":
            qs = Announcement.objects.filter(
                postal_code=user.postal_code
            )
        else:
            qs = Announcement.objects.filter(
                building_key=user.building_key
            )
        if ann_type:
            qs = qs.filter(
                announcement_type=ann_type
            )
        if active_only:
            qs = qs.filter(is_active=True)
            qs = qs.filter(
                Q(expires_at__isnull=True)
                | Q(expires_at__gt=timezone.now())
            )
        return qs

    def perform_create(self, serializer):
        serializer.save(author=self.request.user)
