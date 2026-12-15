from aiogram import F, Router
from aiogram.types import CallbackQuery

from handlers.screens import show_screen
from keyboards.games import GAMES_MENU, moves_keyboard, result_keyboard
from services.games import MOVES, choose_move, flip_coin, game_result, roll_dice

router = Router()


@router.callback_query(F.data == "games")
async def games(callback: CallbackQuery) -> None:
    await show_screen(callback, "🎮 Выбери игру!", GAMES_MENU)


@router.callback_query(F.data.startswith("dice:"))
@router.callback_query(F.data.startswith("coin:"))
async def play_round(callback: CallbackQuery) -> None:
    # Два фильтра ведут в одну функцию, ведь обе игры используют номер раунда.
    # Например, "dice:12".split(":", 1) даёт две строки: "dice" и "12".
    game, number = callback.data.split(":", 1)
    if not number.isascii() or not number.isdecimal() or number.startswith("0"):
        await callback.answer("Открой игру заново через /start.")
        return

    round_number = int(number)
    if game == "dice":
        text = f"🎲 Бросок №{round_number}\n\nВыпало: {roll_dice()}"
        label = "🔄 Бросить ещё раз"
    else:
        text = f"🪙 Бросок №{round_number}\n\n{flip_coin()}!"
        label = "🔄 Подкинуть ещё раз"

    # Даже если два раза подряд выпало 5, номер броска изменился.
    keyboard = result_keyboard(label, f"{game}:{round_number + 1}")
    await show_screen(callback, text, keyboard)


@router.callback_query(F.data == "rps")
async def ask_move(callback: CallbackQuery) -> None:
    await show_screen(callback, "✊ Камень, ножницы, бумага!\n\nСделай ход:", moves_keyboard())


@router.callback_query(F.data.startswith("rps:"))
async def play_rps(callback: CallbackQuery) -> None:
    player = callback.data.split(":", 1)[1]
    # Telegram-клиент может прислать произвольные данные. Проверяем ключ до MOVES[player].
    if player not in MOVES:
        await callback.answer("Выбери ход из списка.")
        return
    computer = choose_move()
    text = (
        f"Твой ход: {MOVES[player]}\nХод бота: {MOVES[computer]}\n\n"
        f"{game_result(player, computer)}"
    )
    await show_screen(callback, text, result_keyboard("🔄 Сыграть ещё раз", "rps"))
