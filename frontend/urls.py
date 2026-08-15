"""URL мінімалістичного фронтенду.

https://docs.djangoproject.com/en/5.0/topics/http/urls/
"""
from django.urls import path
from . import views

urlpatterns = [
    path(
        "",
        views.index,
        name="frontend-index",
    ),
]
