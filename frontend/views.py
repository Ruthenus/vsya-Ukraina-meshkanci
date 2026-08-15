"""Views фронтенду.

https://docs.djangoproject.com/en/5.0/topics/http/views/
"""
from django.shortcuts import render


def index(request):
    """Головна сторінка SPA-подібного UI."""
    return render(
        request,
        "index.html",
    )
