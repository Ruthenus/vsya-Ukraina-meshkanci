from django.apps import AppConfig


class AnnouncementsConfig(AppConfig):
    """Конфіг додатку оголошень.

    https://docs.djangoproject.com/en/5.0/ref/applications/
    """

    default_auto_field = (
        "django.db.models.BigAutoField"
    )
    name = "announcements"
    verbose_name = "Оголошення"
