from aiogram import F, Router
from aiogram.types import CallbackQuery, Message

from handlers.screens import edit_screen, show_screen
from keyboards.main_menu import BACK_MENU, timer_keyboard
from services.timer import DURATIONS, run_async_task

router = Router()

# Номер сообщения уникален только внутри чата. Пара чисел различает таймеры
# из разных чатов и позволяет защититься от двойного нажатия на одну кнопку.
active_timers: set[tuple[int, int]] = set()


@router.callback_query(F.data == "timer")
async def choose_duration(callback: CallbackQuery) -> None:
    await show_screen(callback, "⏱ Выбери длительность таймера:", timer_keyboard())


@router.callback_query(F.data.startswith("timer:"))
async def start_timer(callback: CallbackQuery) -> None:
    # Сначала проверяем строку. Так "timer:abc" и "timer:999" не запустят таймер.
    value = callback.data.split(":", 1)[1]
    if value not in [str(seconds) for seconds in DURATIONS]:
        await callback.answer("Выбери время из предложенных вариантов.", show_alert=True)
        return
    if not isinstance(callback.message, Message):
        await callback.answer("Открой новое меню через /start.")
        return

    message = callback.message
    key = (message.chat.id, message.message_id)
    if key in active_timers:
        await callback.answer("Таймер уже идёт.")
        return

    # До первого await успеваем отметить таймер как активный. Второе нажатие
    # увидит эту отметку, даже если Telegram ещё не успел убрать клавиатуру.
    active_timers.add(key)
    try:
        await callback.answer()
        await count_down(message, int(value))
    finally:
        # finally выполняется и при ошибке, например если сообщение удалили.
        active_timers.discard(key)


async def count_down(message: Message, seconds: int) -> None:
    # На время отсчёта убираем кнопки. Новое меню по /start получит свой ID,
    # и завершившийся таймер не перезапишет игру, открытую в этом меню.
    await edit_screen(
        message,
        f"⏳ Таймер запущен на {seconds} сек.\nПока ждёшь, открой /start и сыграй в игру.",
    )
    result = await run_async_task(seconds)
    await edit_screen(message, result, BACK_MENU)
