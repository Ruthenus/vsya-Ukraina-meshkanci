"""Клавіатури Telegram-бота.

Типи aiogram:
https://docs.aiogram.dev/en/latest/telegram/types/index.html

Офіційний Telegram Bot API:
https://core.telegram.org/bots/api
"""
from aiogram.types import (
    ReplyKeyboardMarkup, KeyboardButton,
)


def main_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="👤 Мій профіль"),
                KeyboardButton(text="🔍 Пошук людей"),
            ],
            [
                KeyboardButton(text="✉️ Повідомлення"),
                KeyboardButton(text="💬 Чат будинку"),
            ],
            [
                KeyboardButton(text="📝 Пости"),
                KeyboardButton(text="📢 Оголошення"),
            ],
            [KeyboardButton(text="🔐 Увійти")],
        ],
        resize_keyboard=True,
    )


def search_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🏠 Мій будинок")],
            [KeyboardButton(text="📮 Мій індекс")],
            [
                KeyboardButton(
                    text="🇺🇦 Пошук по країні"
                ),
            ],
            [KeyboardButton(text="◀️ Назад")],
        ],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def announcements_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(
                    text="📋 Всі оголошення"
                ),
            ],
            [
                KeyboardButton(text="💰 Продаж"),
                KeyboardButton(text="🔍 Шукаю"),
            ],
            [
                KeyboardButton(
                    text="⚠️ Попередження"
                ),
                KeyboardButton(text="🛠️ Послуги"),
            ],
            [
                KeyboardButton(
                    text="➕ Створити оголошення"
                ),
            ],
            [KeyboardButton(text="◀️ Назад")],
        ],
        resize_keyboard=True,
    )
