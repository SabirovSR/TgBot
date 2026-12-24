from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from services.questionnaire import TOPICS


def topic_keyboard() -> InlineKeyboardMarkup:
    # Как и в играх из урока 2, подпись видит человек, а ключ получает обработчик.
    builder = InlineKeyboardBuilder()
    for key, title in TOPICS.items():
        builder.button(text=title, callback_data=f"topic:{key}")
    builder.adjust(1)
    return builder.as_markup()


CONFIRM_MENU = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="✅ Сохранить", callback_data="form:save")],
    [InlineKeyboardButton(text="✏️ Заполнить заново", callback_data="form:retry")],
    [InlineKeyboardButton(text="Отмена", callback_data="form:cancel")],
])
