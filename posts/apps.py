from django.apps import AppConfig


class PostsConfig(AppConfig):
    """Конфіг додатку posts.

    https://docs.djangoproject.com/en/5.0/ref/applications/
    """

    default_auto_field = (
        "django.db.models.BigAutoField"
    )
    name = "posts"
    verbose_name = "Пости"
