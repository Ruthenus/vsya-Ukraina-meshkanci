from django.apps import AppConfig


class ChatConfig(AppConfig):
    """Конфіг чату будинку.

    https://docs.djangoproject.com/en/5.0/ref/applications/
    """

    default_auto_field = (
        "django.db.models.BigAutoField"
    )
    name = "chat"
    verbose_name = "Чат будинку"
