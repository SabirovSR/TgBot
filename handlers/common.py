from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from handlers.screens import show_screen
from keyboards.main_menu import HELP_MENU, MAIN_MENU
from services import get_welcome_text
from services.timer import DURATIONS

router = Router()

HELP_TEXT = (
    "📖 Помощь\n\n"
    "👤 Профиль — посмотреть данные своего аккаунта.\n"
    "🎮 Игры — бросить кубик, подкинуть монету или сыграть с ботом.\n"
    f"⏱ Таймер — выбрать время от {min(DURATIONS)} до {max(DURATIONS)} секунд.\n\n"
    "/form — заполнить анкету в личном чате.\n"
    "/cancel — отменить заполнение.\n"
    "/start — открыть новое меню. Попробуй это, пока идёт таймер!\n"
    "/help — открыть эту подсказку.\n\n"
    "Нажми «Заглушка», чтобы увидеть всплывающее окно."
)


@router.message(CommandStart())
async def start(message: Message, state: FSMContext) -> None:
    # /start работает с любого шага. Подтверждённые данные останутся в профиле.
    await state.clear()
    # Команда — обычное сообщение пользователя. Бот отправляет свой первый экран.
    name = message.from_user.full_name if message.from_user else "друг"
    await message.answer(get_welcome_text(name), reply_markup=MAIN_MENU)


@router.callback_query(F.data == "home")
async def home(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    # В отличие от /start, возврат домой редактирует сообщение, под которым нажали кнопку.
    await show_screen(callback, get_welcome_text(callback.from_user.full_name), MAIN_MENU)


@router.message(Command("help"))
async def help_command(message: Message) -> None:
    await message.answer(HELP_TEXT, reply_markup=HELP_MENU)


@router.callback_query(F.data == "help")
async def help_button(callback: CallbackQuery) -> None:
    await show_screen(callback, HELP_TEXT, HELP_MENU)


@router.callback_query(F.data == "stub")
async def stub(callback: CallbackQuery) -> None:
    # show_alert=True показывает окно с кнопкой ОК. Текст под меню остаётся прежним.
    await callback.answer("Эта функция пока в разработке.", show_alert=True)
