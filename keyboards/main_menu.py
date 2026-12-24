from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from services.timer import DURATIONS

# text читает пользователь, callback_data получает бот. Поэтому подпись кнопки
# можно перевести или украсить эмодзи, сохранив прежний фильтр в обработчике.
# Внешний список — вся клавиатура, каждый внутренний список — один ряд.
MAIN_MENU = InlineKeyboardMarkup(inline_keyboard=[
    [
        InlineKeyboardButton(text="👤 Профиль", callback_data="profile"),
        InlineKeyboardButton(text="🎮 Игры", callback_data="games"),
    ],
    [
        InlineKeyboardButton(text="⏱ Таймер", callback_data="timer"),
        InlineKeyboardButton(text="📖 Помощь", callback_data="help"),
    ],
    [InlineKeyboardButton(text="📝 Анкета", callback_data="form")],
])

HOME = InlineKeyboardButton(text="🏠 Главное меню", callback_data="home")
BACK_MENU = InlineKeyboardMarkup(inline_keyboard=[[HOME]])
PROFILE_MENU = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="🔄 Обновить", callback_data="profile")],
    [HOME],
])
HELP_MENU = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="Заглушка", callback_data="stub")],
    [HOME],
])


def timer_keyboard() -> InlineKeyboardMarkup:
    # Builder удобен, когда количество кнопок зависит от данных.
    builder = InlineKeyboardBuilder()
    for seconds in DURATIONS:
        builder.button(text=f"{seconds} сек", callback_data=f"timer:{seconds}")
    builder.adjust(2)  # Раскладываем варианты по две кнопки в ряд.
    builder.row(HOME)  # Возврат в меню занимает отдельную строку.
    return builder.as_markup()
