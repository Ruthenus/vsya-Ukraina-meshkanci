#!/usr/bin/env python
"""Утиліта командного рядка Django.

Офіційна документація:
https://docs.djangoproject.com/en/5.0/ref/django-admin/
"""
import os
import sys


def main():
    """Запуск адміністративних задач."""
    os.environ.setdefault(
        "DJANGO_SETTINGS_MODULE",
        "config.settings",
    )
    try:
        from django.core.management import (
            execute_from_command_line,
        )
    except ImportError as exc:
        raise ImportError(
            "Не вдалося імпортувати Django. "
            "Чи встановлено його і чи є він у "
            "PYTHONPATH? Чи активовано "
            "віртуальне середовище?"
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
