from aiogram import F, Router
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove

from keyboards.main_menu import MAIN_MENU

router = Router()


@router.message(F.text.in_({"Профиль", "Бросить кубик", "Таймер 5 сек", "Заглушка", "Помощь"}))
async def old_keyboard(message: Message) -> None:
    # У учеников после первого урока могла сохраниться клавиатура под полем ввода.
    # Telegram принимает только одну разметку за раз, поэтому здесь два сообщения.
    await message.answer("Кнопки переехали под сообщение.", reply_markup=ReplyKeyboardRemove())
    await message.answer("Выбери действие:", reply_markup=MAIN_MENU)


@router.message()
async def unknown_message(message: Message) -> None:
    await message.answer("Используй кнопки под сообщением или введи /help.", reply_markup=MAIN_MENU)


@router.callback_query()
async def unknown_button(callback: CallbackQuery) -> None:
    # Старые сообщения остаются в чате даже после обновления кода.
    await callback.answer("Эта кнопка устарела. Открой меню через /start.", show_alert=True)
