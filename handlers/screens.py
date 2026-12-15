"""Общие действия для экранов, открываемых по кнопке."""

from aiogram.exceptions import TelegramBadRequest
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, Message


async def edit_screen(
    message: Message, text: str, keyboard: InlineKeyboardMarkup | None = None
) -> None:
    try:
        # Меняем и текст, и кнопки одним запросом. При keyboard=None кнопки исчезнут.
        await message.edit_text(text, reply_markup=keyboard)
    except TelegramBadRequest as error:
        # Два быстрых нажатия могут привести к одному и тому же экрану.
        # Telegram отклоняет повторное редактирование. Прочие ошибки важны для отладки.
        if "message is not modified" not in error.message:
            raise


async def show_screen(
    callback: CallbackQuery, text: str, keyboard: InlineKeyboardMarkup
) -> None:
    # В inline-режиме Telegram иногда присылает только идентификатор сообщения,
    # а старое сообщение может стать недоступным. Тогда предложим открыть новое.
    if not isinstance(callback.message, Message):
        await callback.answer("Открой новое меню через /start.", show_alert=True)
        return

    # answer() завершает индикатор на кнопке. Само сообщение меняет edit_text().
    await callback.answer()
    await edit_screen(callback.message, text, keyboard)
