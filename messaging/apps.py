from django.apps import AppConfig


class MessagingConfig(AppConfig):
    """Конфіг приватних повідомлень.

    https://docs.djangoproject.com/en/5.0/ref/applications/
    """

    default_auto_field = (
        "django.db.models.BigAutoField"
    )
    name = "messaging"
    verbose_name = "Приватні повідомлення"
