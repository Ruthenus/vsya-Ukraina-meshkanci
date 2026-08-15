from django.apps import AppConfig


class UsersConfig(AppConfig):
    """Конфігурація додатку users.

    https://docs.djangoproject.com/en/5.0/ref/applications/
    """

    default_auto_field = (
        "django.db.models.BigAutoField"
    )
    name = "users"
    verbose_name = "Жителі"
