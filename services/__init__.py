"""Сервисы работают с обычными значениями Python и ничего не знают о Telegram."""

# Старые импорты из первого урока продолжают работать после разделения файла.
from .games import roll_dice
from .timer import run_async_task


def get_welcome_text(user_name: str) -> str:
    return f"👋 Привет, {user_name}!\n\nВыбери действие:"
