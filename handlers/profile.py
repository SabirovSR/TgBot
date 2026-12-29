from aiogram import F, Router
from aiogram.types import CallbackQuery, Message, User

from handlers.screens import show_screen
from keyboards.main_menu import PROFILE_MENU
from services.questionnaire import plans

router = Router()


def profile_text(user: User) -> str:
    # У аккаунта может не быть username. Проверка спасает нас от надписи @None.
    username = f"@{user.username}" if user.username else "не указан"
    language = user.language_code or "не указан"
    premium = "Да" if user.is_premium else "Нет"
    return (
        f"👤 Твой профиль\n\nИмя: {user.full_name}\nUsername: {username}\n"
        f"ID: {user.id}\nЯзык: {language}\nTelegram Premium: {premium}"
    )


@router.callback_query(F.data == "profile")
async def profile(callback: CallbackQuery) -> None:
    # callback.from_user — нажавший кнопку. Автор callback.message — сам бот.
    text = profile_text(callback.from_user)
    if callback.message and callback.message.chat.type != "private":
        # В группе текст одного сообщения видят все. Личные данные покажем только игроку.
        await callback.answer(text[:200], show_alert=True)
        return
    # Ответы анкеты видны только в личном чате после подтверждения.
    # TODO 5. Когда get_plan будет готова, замени чтение из словаря
    # вызовом функции из services.database. Где здесь понадобится await?
    plan = plans.get(callback.from_user.id)
    if plan:
        text += "\n\n📚 Мой план\n" + plan.summary()
    else:
        text += "\n\nЗаполни анкету через /form."
    if isinstance(callback.message, Message) and callback.message.text == text:
        await callback.answer("Данные уже актуальны.")
        return
    await show_screen(callback, text, PROFILE_MENU)
