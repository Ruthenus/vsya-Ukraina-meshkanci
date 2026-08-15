"""Views приватних повідомлень.

https://www.django-rest-framework.org/api-guide/viewsets/
https://docs.djangoproject.com/en/5.0/topics/db/aggregation/
"""
from rest_framework import (
    viewsets, permissions, status, mixins,
)
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from django.db.models import Q, Count
from drf_spectacular.utils import (
    extend_schema, extend_schema_view,
    OpenApiParameter,
)
from .models import DirectMessage
from .serializers import DirectMessageSerializer


class IsParticipant(permissions.BasePermission):
    """Лише учасник діалогу."""

    def has_object_permission(
        self, request, view, obj
    ):
        return (
            obj.sender == request.user
            or obj.recipient == request.user
        )


@extend_schema_view(
    list=extend_schema(
        summary="Мої приватні повідомлення",
        parameters=[
            OpenApiParameter(
                name="with_user",
                description="ID співрозмовника",
                required=False, type=int,
            ),
            OpenApiParameter(
                name="unread_only",
                description="Лише непрочитані",
                required=False, type=bool,
            ),
        ],
    ),
    create=extend_schema(
        summary="Надіслати приватне"
    ),
)
class DirectMessageViewSet(
    mixins.CreateModelMixin,
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.DestroyModelMixin,
    viewsets.GenericViewSet,
):
    serializer_class = DirectMessageSerializer
    permission_classes = [
        permissions.IsAuthenticated,
        IsParticipant,
    ]
    http_method_names = [
        "get", "post", "delete",
        "head", "options",
    ]

    def get_queryset(self):
        user = self.request.user
        qs = DirectMessage.objects.filter(
            Q(sender=user) | Q(recipient=user)
        ).select_related("sender", "recipient")

        with_user = self.request.query_params.get(
            "with_user"
        )
        if with_user:
            try:
                other_id = int(with_user)
                qs = qs.filter(
                    Q(
                        sender=user,
                        recipient_id=other_id,
                    )
                    | Q(
                        sender_id=other_id,
                        recipient=user,
                    )
                ).order_by("created_at")
            except (ValueError, TypeError):
                pass

        unread = self.request.query_params.get(
            "unread_only", ""
        ).lower()
        if unread in ("1", "true", "yes"):
            qs = qs.filter(
                recipient=user, is_read=False,
            )
        return qs

    def perform_create(self, serializer):
        serializer.save()

    @extend_schema(
        summary="Позначити діалог прочитаним"
    )
    @action(
        detail=False, methods=["post"],
        url_path="mark-read",
    )
    def mark_read(self, request):
        other_id = request.data.get("with_user")
        if not other_id:
            return Response(
                {"detail": "Потрібен with_user"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        updated = DirectMessage.objects.filter(
            sender_id=other_id,
            recipient=request.user,
            is_read=False,
        ).update(is_read=True)
        return Response(
            {"marked_read": updated}
        )


class ConversationsView(APIView):
    """Список діалогів поточного юзера."""

    permission_classes = [
        permissions.IsAuthenticated,
    ]

    @extend_schema(summary="Список моїх діалогів")
    def get(self, request):
        user = request.user
        messages = DirectMessage.objects.filter(
            Q(sender=user) | Q(recipient=user)
        ).select_related("sender", "recipient")

        partners = {}
        for msg in messages.order_by(
            "-created_at"
        ):
            other = (
                msg.recipient
                if msg.sender_id == user.id
                else msg.sender
            )
            if other.id not in partners:
                partners[other.id] = {
                    "user": other,
                    "last_message": msg,
                }

        unread = (
            DirectMessage.objects.filter(
                recipient=user, is_read=False,
            )
            .values("sender_id")
            .annotate(cnt=Count("id"))
        )
        unread_map = {
            u["sender_id"]: u["cnt"]
            for u in unread
        }

        results = []
        for pid, data in partners.items():
            u = data["user"]
            results.append({
                "user": {
                    "id": u.id,
                    "username": u.username,
                    "first_name": u.first_name,
                    "last_name": u.last_name,
                    "full_address": u.full_address,
                    "is_address_verified": (
                        u.is_address_verified
                    ),
                    "avatar": (
                        u.avatar.url
                        if u.avatar else None
                    ),
                },
                "last_message": (
                    DirectMessageSerializer(
                        data["last_message"],
                        context={
                            "request": request,
                        },
                    ).data
                ),
                "unread_count": unread_map.get(
                    pid, 0
                ),
            })

        results.sort(
            key=lambda x: x["last_message"][
                "created_at"
            ],
            reverse=True,
        )
        return Response({
            "count": len(results),
            "results": results,
        })
