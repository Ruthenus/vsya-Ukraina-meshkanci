"""Views користувачів і пошуку.

Generic views:
https://www.django-rest-framework.org/api-guide/generic-views/

APIView:
https://www.django-rest-framework.org/api-guide/views/

Права доступу:
https://www.django-rest-framework.org/api-guide/permissions/

extend_schema (drf-spectacular):
https://drf-spectacular.readthedocs.io/en/latest/customization.html
"""
from rest_framework import (
    generics,
    permissions,
    status,
)
from rest_framework.response import Response
from rest_framework.views import APIView
from django.contrib.auth import get_user_model
from django.utils import timezone
from drf_spectacular.utils import (
    extend_schema,
    OpenApiParameter,
)

from .serializers import (
    UserSerializer,
    RegisterSerializer,
    AddressVerificationSerializer,
    LinkTelegramSerializer,
)

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    """Реєстрація нового жителя.

    https://www.django-rest-framework.org/api-guide/generic-views/#createapiview
    """

    queryset = User.objects.all()
    serializer_class = RegisterSerializer
    permission_classes = [
        permissions.AllowAny,
    ]

    @extend_schema(
        summary="Реєстрація жителя",
    )
    def post(self, request, *args, **kwargs):
        return super().post(
            request, *args, **kwargs
        )


class MeView(generics.RetrieveUpdateAPIView):
    """Профіль поточного користувача.

    https://www.django-rest-framework.org/api-guide/generic-views/#retrieveupdateapiview
    """

    serializer_class = UserSerializer
    permission_classes = [
        permissions.IsAuthenticated,
    ]

    def get_object(self):
        return self.request.user

    @extend_schema(summary="Мій профіль")
    def get(self, request, *args, **kwargs):
        return super().get(
            request, *args, **kwargs
        )

    @extend_schema(summary="Оновити профіль")
    def patch(self, request, *args, **kwargs):
        return super().patch(
            request, *args, **kwargs
        )


class NeighborsSearchView(APIView):
    """Пошук жителів по всій країні.

    Публічний шлях:
    https://nomer.org/allUkraine

    Потрібен хоча б один фільтр.
    """

    permission_classes = [
        permissions.IsAuthenticated,
    ]

    @extend_schema(
        summary=(
            "Пошук жителів за адресою "
            "(по всій країні)"
        ),
        parameters=[
            OpenApiParameter(
                name="last_name",
                description="Прізвище",
                required=False,
                type=str,
            ),
            OpenApiParameter(
                name="first_name",
                description="Імʼя",
                required=False,
                type=str,
            ),
            OpenApiParameter(
                name="patronymic",
                description="По батькові",
                required=False,
                type=str,
            ),
            OpenApiParameter(
                name="postal_code",
                description="Поштовий індекс",
                required=False,
                type=str,
            ),
            OpenApiParameter(
                name="region",
                description="Область",
                required=False,
                type=str,
            ),
            OpenApiParameter(
                name="city",
                description="Місто",
                required=False,
                type=str,
            ),
            OpenApiParameter(
                name="street",
                description=(
                    "Вулиця (частковий збіг)"
                ),
                required=False,
                type=str,
            ),
            OpenApiParameter(
                name="building",
                description="Номер будинку",
                required=False,
                type=str,
            ),
            OpenApiParameter(
                name="apartment",
                description="Квартира",
                required=False,
                type=str,
            ),
            OpenApiParameter(
                name="corpus",
                description="Корпус",
                required=False,
                type=int,
            ),
            OpenApiParameter(
                name="username",
                description="Імʼя користувача",
                required=False,
                type=str,
            ),
            OpenApiParameter(
                name="verified_only",
                description=(
                    "Лише підтверджені адреси"
                ),
                required=False,
                type=bool,
            ),
        ],
    )
    def get(self, request):
        user = request.user
        params = request.query_params

        qs = User.objects.exclude(id=user.id)
        has_filter = False

        if postal_code := params.get(
            "postal_code"
        ):
            qs = qs.filter(
                postal_code=postal_code
            )
            has_filter = True

        if city := params.get("city"):
            qs = qs.filter(city__iexact=city)
            has_filter = True

        if street := params.get("street"):
            qs = qs.filter(
                street__icontains=street
            )
            has_filter = True

        if building := params.get("building"):
            qs = qs.filter(
                building__iexact=building
            )
            has_filter = True

        if apartment := params.get(
            "apartment"
        ):
            qs = qs.filter(
                apartment__iexact=apartment
            )
            has_filter = True

        if corpus := params.get("corpus"):
            qs = qs.filter(
                corpus__iexact=corpus
            )
            has_filter = True

        if username := params.get("username"):
            qs = qs.filter(
                username__icontains=username
            )
            has_filter = True

        if last_name := params.get("last_name"):
            qs = qs.filter(
                last_name__icontains=last_name
            )
            has_filter = True

        if first_name := params.get("first_name"):
            qs = qs.filter(
                first_name__icontains=first_name
            )
            has_filter = True

        if patronymic := params.get("patronymic"):
            qs = qs.filter(
                patronymic__icontains=patronymic
            )
            has_filter = True

        if region := params.get("region"):
            qs = qs.filter(region__iexact=region)
            has_filter = True

        if not has_filter:
            return Response(
                {
                    "detail": (
                        "Вкажіть хоча б один "
                        "параметр: postal_code, "
                        "city, street, building, "
                        "apartment, corpus або "
                        "username"
                    ),
                    "count": 0,
                    "results": [],
                },
                status=(
                    status.HTTP_400_BAD_REQUEST
                ),
            )

        verified = params.get(
            "verified_only", ""
        ).lower()
        if verified in ("1", "true", "yes"):
            qs = qs.filter(
                is_address_verified=True
            )

        qs = qs.order_by(
            "region",
            "city",
            "street",
            "building",
            "corpus",
            "apartment",
        )

        total = qs.count()
        qs = qs[:100]

        serializer = UserSerializer(
            qs, many=True
        )
        note = None
        if total > 100:
            note = (
                "Показано максимум "
                "100 результатів"
            )
        return Response(
            {
                "count": total,
                "results": serializer.data,
                "note": note,
            }
        )


class AddressVerificationView(APIView):
    """Підтвердити або відхилити адресу.

    Доступ: staff, superuser або модератор
    того самого будинку.
    """

    permission_classes = [
        permissions.IsAuthenticated,
    ]

    @extend_schema(
        summary="Підтвердити адресу жителя",
        request=AddressVerificationSerializer,
    )
    def post(self, request):
        serializer = (
            AddressVerificationSerializer(
                data=request.data
            )
        )
        serializer.is_valid(
            raise_exception=True
        )

        target = User.objects.get(
            pk=serializer.validated_data[
                "user_id"
            ]
        )
        approve = serializer.validated_data[
            "approve"
        ]
        moderator = request.user

        if not moderator.can_verify_user(
            target
        ):
            return Response(
                {
                    "detail": (
                        "Немає прав "
                        "підтверджувати цього "
                        "користувача"
                    ),
                },
                status=(
                    status.HTTP_403_FORBIDDEN
                ),
            )

        if approve:
            target.is_address_verified = True
            target.verified_at = (
                timezone.now()
            )
            target.verified_by = moderator
            target.save(
                update_fields=[
                    "is_address_verified",
                    "verified_at",
                    "verified_by",
                ]
            )
            return Response(
                {
                    "status": "verified",
                    "user": UserSerializer(
                        target
                    ).data,
                }
            )

        target.is_address_verified = False
        target.verified_at = None
        target.verified_by = None
        target.save(
            update_fields=[
                "is_address_verified",
                "verified_at",
                "verified_by",
            ]
        )
        return Response(
            {
                "status": "rejected",
                "user": UserSerializer(
                    target
                ).data,
            }
        )



class LinkTelegramView(APIView):
    """Привʼязати Telegram ID до поточного акаунта.

    POST {"telegram_id": 123456789}
    Або відвʼязати: POST {"telegram_id": null}
    через окремий Unlink — тут лише привʼязка.
    """

    permission_classes = [
        permissions.IsAuthenticated,
    ]

    @extend_schema(
        summary="Привʼязати Telegram ID",
        request=LinkTelegramSerializer,
    )
    def post(self, request):
        ser = LinkTelegramSerializer(
            data=request.data
        )
        ser.is_valid(raise_exception=True)
        tg_id = ser.validated_data[
            "telegram_id"
        ]
        # Чи вже зайнятий іншим юзером?
        taken = User.objects.filter(
            telegram_id=tg_id
        ).exclude(pk=request.user.pk).exists()
        if taken:
            return Response(
                {
                    "detail": (
                        "Цей Telegram ID уже "
                        "привʼязано до іншого "
                        "акаунта"
                    ),
                },
                status=status.HTTP_400_BAD_REQUEST,
            )
        request.user.telegram_id = tg_id
        request.user.save(
            update_fields=["telegram_id"]
        )
        return Response(
            {
                "status": "linked",
                "telegram_id": tg_id,
                "user": UserSerializer(
                    request.user
                ).data,
            }
        )

    @extend_schema(
        summary="Відвʼязати Telegram ID",
    )
    def delete(self, request):
        request.user.telegram_id = None
        request.user.save(
            update_fields=["telegram_id"]
        )
        return Response(
            {"status": "unlinked"}
        )
