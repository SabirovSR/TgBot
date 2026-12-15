"""Правила игр можно проверить в тестах даже без токена бота."""

import random

# Ключ нужен для callback_data, значение увидит игрок на кнопке и в результате.
MOVES = {"rock": "🪨 Камень", "scissors": "✂️ Ножницы", "paper": "📄 Бумага"}


def roll_dice() -> int:
    # Обе границы randint включены: может выпасть и 1, и 6.
    return random.randint(1, 6)


def flip_coin() -> str:
    return random.choice(["Орёл", "Решка"])


def choose_move() -> str:
    # list(словарь) даёт список его ключей. Бот выбирает из тех же ходов, что и игрок.
    return random.choice(list(MOVES))


def game_result(player: str, computer: str) -> str:
    """Для двух известных ходов результат всегда один и тот же."""
    # Читаем слева направо: камень побеждает ножницы, ножницы — бумагу и т. д.
    beats = {"rock": "scissors", "scissors": "paper", "paper": "rock"}
    if player == computer:
        return "🤝 Ничья!"
    if beats[player] == computer:
        return "🏆 Ты победил!"
    return "🤖 Бот победил!"
