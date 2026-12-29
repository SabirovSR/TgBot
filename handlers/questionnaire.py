"""Урок 3. Каждый шаг анкеты обрабатывает отдельное событие Telegram."""

from sqlite3 import Error as SQLiteError

from aiogram import F, Router
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from handlers.screens import edit_screen
from keyboards.main_menu import MAIN_MENU
from keyboards.questionnaire import CONFIRM_MENU, topic_keyboard
from services.database import save_plan
from services.questionnaire import TOPICS, StudyPlan, parse_minutes, parse_nickname, plans

router = Router()


class Form(StatesGroup):
    # Состояние отвечает на вопрос «Какой ответ бот ждёт сейчас?».
    # Например, текст «15» на первом шаге будет ником, на втором — числом минут.
    nickname = State()
    minutes = State()
    topic = State()
    confirm = State()


FIRST_QUESTION = (
    "📝 Анкета · 1/3\nКак тебя называть? Напиши ник от 2 до 24 символов.\n\n"
    "После подтверждения план сохранится в SQLite. Для выхода введи /cancel."
)


@router.message(Command("form"))
async def start_form(message: Message, state: FSMContext) -> None:
    if message.chat.type != "private":
        await message.answer("Открой личный чат с ботом и введи /form.")
        return
    # aiogram передаёт контекст именно этого пользователя в этом чате.
    # clear() удаляет черновик. Ранее подтверждённая анкета хранится отдельно.
    await state.clear()
    await state.set_state(Form.nickname)
    await message.answer(FIRST_QUESTION)


@router.callback_query(F.data == "form")
async def open_form(callback: CallbackQuery, state: FSMContext) -> None:
    if not isinstance(callback.message, Message) or callback.message.chat.type != "private":
        await callback.answer("Заполни анкету в личном чате через /form.", show_alert=True)
        return
    await callback.answer()
    await state.clear()
    await state.set_state(Form.nickname)
    await edit_screen(callback.message, FIRST_QUESTION)


@router.message(Command("cancel"))
async def cancel_form(message: Message, state: FSMContext) -> None:
    active = await state.get_state()
    await state.clear()
    text = "Заполнение отменено." if active else "Сейчас нет открытой анкеты."
    await message.answer(text, reply_markup=MAIN_MENU)


@router.message(Form.nickname)
async def receive_nickname(message: Message, state: FSMContext) -> None:
    nickname = parse_nickname(message.text)
    if nickname is None:
        # Возвращаемся из функции без set_state(): следующий ответ попадёт сюда же.
        await message.answer("Пришли ник текстом, от 2 до 24 символов. Выход — /cancel.")
        return
    await state.update_data(nickname=nickname)
    await state.set_state(Form.minutes)
    await message.answer(
        f"⏱ Анкета · 2/3\n{nickname}, сколько минут выделишь на занятие? "
        "Введи целое число от 5 до 120.\n\n/cancel — выйти."
    )


@router.message(Form.minutes)
async def receive_minutes(message: Message, state: FSMContext) -> None:
    minutes = parse_minutes(message.text)
    if minutes is None:
        await message.answer("Нужно целое число от 5 до 120. Например, 30. Выход — /cancel.")
        return
    # Дальше ждём нажатие кнопки. Запоминаем номер сообщения с этой клавиатурой,
    # чтобы клик по старой анкете не изменил новую.
    await state.update_data(minutes=minutes)
    await state.set_state(Form.topic)
    prompt = await message.answer(
        "📚 Анкета · 3/3\nЧто хочешь изучать?\n\n/cancel — выйти.",
        reply_markup=topic_keyboard(),
    )
    if await state.get_state() == Form.topic.state:
        await state.update_data(prompt_id=prompt.message_id)


@router.callback_query(Form.topic, F.data.startswith("topic:"))
async def receive_topic(callback: CallbackQuery, state: FSMContext) -> None:
    data = await state.get_data()
    message = callback.message
    if not isinstance(message, Message) or message.message_id != data.get("prompt_id"):
        await callback.answer("Выбери тему в последней анкете.")
        return
    key = callback.data.split(":", 1)[1]
    if key not in TOPICS:
        await callback.answer("Выбери одну из предложенных тем.")
        return

    # get_data() вернул ответы из двух предыдущих сообщений. Добавим выбор с кнопки.
    plan = StudyPlan(data["nickname"], data["minutes"], TOPICS[key])
    await state.update_data(plan=plan)
    await state.set_state(Form.confirm)
    await callback.answer()
    await edit_screen(message, "Проверь ответы\n\n" + plan.summary(), CONFIRM_MENU)


@router.callback_query(Form.confirm, F.data.in_({"form:save", "form:retry", "form:cancel"}))
async def finish_form(callback: CallbackQuery, state: FSMContext) -> None:
    data = await state.get_data()
    message = callback.message
    if not isinstance(message, Message) or message.message_id != data.get("prompt_id"):
        await callback.answer("Открой последнюю анкету.")
        return

    if callback.data == "form:retry":
        await state.clear()
        await state.set_state(Form.nickname)
        await callback.answer()
        await edit_screen(message, FIRST_QUESTION)
        return

    if callback.data == "form:save":
        # До нажатия «Сохранить» ответы живут только в черновике FSM.
        try:
            await save_plan(callback.from_user.id, data["plan"])
        except SQLiteError:
            # Не очищаем состояние. Кнопкой можно повторить попытку.
            await callback.answer("Не удалось записать план. Попробуй ещё раз.", show_alert=True)
            return
        # Временно оставляем и прежний способ чтения до практики с SELECT.
        plans[callback.from_user.id] = data["plan"]
        text = "✅ Анкета сохранена в SQLite. Открой «Профиль»."
    else:
        text = "Заполнение отменено."
    await state.clear()
    await callback.answer()
    await edit_screen(message, text, MAIN_MENU)


@router.message(Form.topic)
@router.message(Form.confirm)
async def remind_about_buttons(message: Message) -> None:
    await message.answer("Нажми кнопку в последней анкете или введи /cancel.")


@router.callback_query(StateFilter(Form))
async def other_button(callback: CallbackQuery) -> None:
    # Например, пользователь открыл старое меню посреди заполнения.
    await callback.answer("Заверши анкету или введи /cancel.")
