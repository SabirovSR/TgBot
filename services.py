import asyncio
import random


def get_welcome_text(user_name: str) -> str:
    return f"Привет, {user_name}! Выбери действие в меню."


def roll_dice() -> int:
    return random.randint(1, 6)


async def run_async_task(seconds: int = 5) -> str:
    # Пока таймер ждёт, цикл событий может выполнять другие обработчики.
    await asyncio.sleep(seconds)
    return f"Таймер завершён! Прошло секунд: {seconds}."
