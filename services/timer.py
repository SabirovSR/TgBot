import asyncio

# Этот набор используют и клавиатура, и проверка входящих нажатий.
DURATIONS = (5, 10, 15, 30)


async def run_async_task(seconds: int = 5) -> str:
    # await приостанавливает только текущую задачу. В это время цикл событий
    # может принять /start или выполнить обработчик кнопки другого пользователя.
    await asyncio.sleep(seconds)
    return f"⏰ Таймер завершён! Прошло {seconds} сек."
