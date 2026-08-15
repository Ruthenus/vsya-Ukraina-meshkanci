"""Коренева конфігурація URL.

Публічний базовий шлях як у:
https://nomer.org/allUkraine

Диспетчер URL Django:
https://docs.djangoproject.com/en/5.0/topics/http/urls/

Роутери DRF:
https://www.django-rest-framework.org/api-guide/routers/

Views Simple JWT:
https://django-rest-framework-simplejwt.readthedocs.io/en/latest/getting_started.html

Views drf-spectacular:
https://drf-spectacular.readthedocs.io/en/latest/readme.html#installation
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularSwaggerView,
    SpectacularRedocView,
)

from users.views import (
    RegisterView,
    MeView,
    NeighborsSearchView,
    AddressVerificationView,
    LinkTelegramView,
)
from posts.views import PostViewSet
from announcements.views import (
    AnnouncementViewSet,
)
from chat.views import BuildingMessageViewSet
from messaging.views import (
    DirectMessageViewSet,
    ConversationsView,
)

# https://www.django-rest-framework.org/api-guide/routers/#defaultrouter
router = DefaultRouter()
router.register(
    r"posts",
    PostViewSet,
    basename="post",
)
router.register(
    r"announcements",
    AnnouncementViewSet,
    basename="announcement",
)
router.register(
    r"chat",
    BuildingMessageViewSet,
    basename="chat",
)
router.register(
    r"messages",
    DirectMessageViewSet,
    basename="message",
)

# Префікс як на nomer.org/allUkraine
API_PREFIX = "allUkraine/"

urlpatterns = [
    path("admin/", admin.site.urls),
    # Мінімалістичний фронтенд
    path(
        "",
        include("frontend.urls"),
    ),
    # Автентифікація (JWT)
    path(
        f"{API_PREFIX}auth/register/",
        RegisterView.as_view(),
        name="register",
    ),
    path(
        f"{API_PREFIX}auth/login/",
        TokenObtainPairView.as_view(),
        name="token_obtain_pair",
    ),
    path(
        f"{API_PREFIX}auth/refresh/",
        TokenRefreshView.as_view(),
        name="token_refresh",
    ),
    # Користувачі / пошук
    path(
        f"{API_PREFIX}me/",
        MeView.as_view(),
        name="me",
    ),
    path(
        f"{API_PREFIX}search/",
        NeighborsSearchView.as_view(),
        name="search",
    ),
    path(
        f"{API_PREFIX}address/verify/",
        AddressVerificationView.as_view(),
        name="address-verify",
    ),
    path(
        f"{API_PREFIX}telegram/link/",
        LinkTelegramView.as_view(),
        name="telegram-link",
    ),
    # Список приватних діалогів
    path(
        f"{API_PREFIX}conversations/",
        ConversationsView.as_view(),
        name="conversations",
    ),
    # ViewSet-и під /allUkraine/
    path(
        API_PREFIX,
        include(router.urls),
    ),
    # Схема OpenAPI + Swagger UI
    path(
        f"{API_PREFIX}schema/",
        SpectacularAPIView.as_view(),
        name="schema",
    ),
    path(
        f"{API_PREFIX}docs/",
        SpectacularSwaggerView.as_view(
            url_name="schema",
        ),
        name="swagger-ui",
    ),
    path(
        f"{API_PREFIX}redoc/",
        SpectacularRedocView.as_view(
            url_name="schema",
        ),
        name="redoc",
    ),
]

if settings.DEBUG:
    # https://docs.djangoproject.com/en/5.0/howto/static-files/#serving-files-uploaded-by-a-user-during-development
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT,
    )
