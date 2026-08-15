"""Налаштування Django: «Вся Україна — жителі».

Публічний шлях (концепт):
https://nomer.org/allUkraine

Документація Django Settings:
https://docs.djangoproject.com/en/5.0/ref/settings/

Django REST Framework:
https://www.django-rest-framework.org/api-guide/settings/

Simple JWT:
https://django-rest-framework-simplejwt.readthedocs.io/en/latest/

drf-spectacular (OpenAPI / Swagger):
https://drf-spectacular.readthedocs.io/en/latest/

django-cors-headers:
https://github.com/adamchainz/django-cors-headers
"""

from pathlib import Path
from datetime import timedelta

# https://docs.djangoproject.com/en/5.0/ref/settings/#base-dir
BASE_DIR = Path(__file__).resolve().parent.parent

# Увага: змініть у продакшені!
# https://docs.djangoproject.com/en/5.0/ref/settings/#secret-key
SECRET_KEY = (
    "django-insecure-change-me-"
    "nomer-org-allUkraine-2026"
)

# https://docs.djangoproject.com/en/5.0/ref/settings/#debug
DEBUG = True

ALLOWED_HOSTS = ["*"]

# https://docs.djangoproject.com/en/5.0/ref/settings/#installed-apps
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Сторонні пакети
    "rest_framework",
    "rest_framework_simplejwt",
    "corsheaders",
    "drf_spectacular",
    # Локальні додатки
    "users",
    "posts",
    "announcements",
    "chat",
    "messaging",
    "frontend",
]

# https://docs.djangoproject.com/en/5.0/topics/http/middleware/
MIDDLEWARE = [
    "django.middleware.security."
    "SecurityMiddleware",
    "django.contrib.sessions.middleware."
    "SessionMiddleware",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware."
    "AuthenticationMiddleware",
    "django.contrib.messages.middleware."
    "MessageMiddleware",
    "django.middleware.clickjacking."
    "XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": (
            "django.template.backends.django."
            "DjangoTemplates"
        ),
        "DIRS": [BASE_DIR / "frontend" / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template."
                "context_processors.debug",
                "django.template."
                "context_processors.request",
                "django.contrib.auth."
                "context_processors.auth",
                "django.contrib.messages."
                "context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# База даних (SQLite для розробки)
# https://docs.djangoproject.com/en/5.0/ref/settings/#databases
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

# Валідатори паролів
# https://docs.djangoproject.com/en/5.0/topics/auth/passwords/
AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": (
            "django.contrib.auth."
            "password_validation."
            "UserAttributeSimilarityValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth."
            "password_validation."
            "MinimumLengthValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth."
            "password_validation."
            "CommonPasswordValidator"
        ),
    },
    {
        "NAME": (
            "django.contrib.auth."
            "password_validation."
            "NumericPasswordValidator"
        ),
    },
]

LANGUAGE_CODE = "uk"
TIME_ZONE = "Europe/Kyiv"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [
    BASE_DIR / "frontend" / "static",
]
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

# https://docs.djangoproject.com/en/5.0/ref/settings/#default-auto-field
DEFAULT_AUTO_FIELD = (
    "django.db.models.BigAutoField"
)

# Кастомна модель користувача
# https://docs.djangoproject.com/en/5.0/topics/auth/customizing/#substituting-a-custom-user-model
AUTH_USER_MODEL = "users.User"

# https://www.django-rest-framework.org/api-guide/settings/
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": (
        "rest_framework_simplejwt."
        "authentication.JWTAuthentication",
    ),
    "DEFAULT_PERMISSION_CLASSES": (
        "rest_framework.permissions."
        "IsAuthenticated",
    ),
    "DEFAULT_PAGINATION_CLASS": (
        "rest_framework.pagination."
        "PageNumberPagination"
    ),
    "PAGE_SIZE": 20,
    "DEFAULT_SCHEMA_CLASS": (
        "drf_spectacular.openapi.AutoSchema"
    ),
    "DEFAULT_FILTER_BACKENDS": [
        "rest_framework.filters.SearchFilter",
        "rest_framework.filters.OrderingFilter",
    ],
}

# https://django-rest-framework-simplejwt.readthedocs.io/en/latest/settings.html
SIMPLE_JWT = {
    "ACCESS_TOKEN_LIFETIME": timedelta(
        hours=12
    ),
    "REFRESH_TOKEN_LIFETIME": timedelta(
        days=7
    ),
    "ROTATE_REFRESH_TOKENS": True,
    "BLACKLIST_AFTER_ROTATION": False,
    "AUTH_HEADER_TYPES": ("Bearer",),
}

# Лише для розробки! Обмежте у продакшені.
# https://github.com/adamchainz/django-cors-headers
CORS_ALLOW_ALL_ORIGINS = True

# https://drf-spectacular.readthedocs.io/en/latest/settings.html
SPECTACULAR_SETTINGS = {
    "TITLE": "Вся Україна — жителі API",
    "DESCRIPTION": (
        "Довідник мешканців і соціальна "
        "мережа за адресою.\n\n"
        "Публічний шлях: "
        "https://nomer.org/allUkraine\n\n"
        "Можливості:\n"
        "- Пошук людей по всій країні\n"
        "- Приватні повідомлення\n"
        "- Пости та чат будинку\n"
        "- Оголошення\n"
        "- Підтвердження адреси"
    ),
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
    "COMPONENT_SPLIT_REQUEST": True,
}
