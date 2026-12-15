from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from keyboards.main_menu import HOME
from services.games import MOVES

# Последняя часть dice:1 — номер предстоящего броска. У каждого сообщения
# своя кнопка со своим номером, поэтому игроки не делят общий счётчик.
GAMES_MENU = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="🎲 Бросить кубик", callback_data="dice:1")],
    [InlineKeyboardButton(text="🪙 Орёл или решка", callback_data="coin:1")],
    [InlineKeyboardButton(text="✊ Камень, ножницы, бумага", callback_data="rps")],
    [HOME],
])

BACK_TO_GAMES = InlineKeyboardButton(text="⬅️ К выбору игры", callback_data="games")


def result_keyboard(label: str, action: str) -> InlineKeyboardMarkup:
    # Для трёх игр меняется только первая кнопка. Остальную разметку переиспользуем.
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=label, callback_data=action)],
        [BACK_TO_GAMES],
        [HOME],
    ])


def moves_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for move, label in MOVES.items():
        builder.button(text=label, callback_data=f"rps:{move}")
    builder.adjust(3)
    builder.row(BACK_TO_GAMES)
    return builder.as_markup()
