import asyncio
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import KeyboardButton, Message, ReplyKeyboardMarkup
from dotenv import load_dotenv

from services import get_welcome_text, roll_dice, run_async_task


MENU = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Профиль"), KeyboardButton(text="Бросить кубик")],
        [KeyboardButton(text="Таймер 5 сек"), KeyboardButton(text="Помощь")],
    ],
    resize_keyboard=True,
)


def register_handlers(dp: Dispatcher) -> None:
    @dp.message(CommandStart())
    async def start(message: Message) -> None:
        name = message.from_user.full_name if message.from_user else "друг"
        await message.answer(get_welcome_text(name), reply_markup=MENU)

    @dp.message(Command("help"))
    @dp.message(F.text == "Помощь")
    async def show_help(message: Message) -> None:
        await message.answer(
            "Профиль — твоё имя и ID. Кубик — число от 1 до 6. "
            "Запусти таймер и попробуй бросить кубик, пока идут 5 секунд.",
            reply_markup=MENU,
        )

    @dp.message(F.text == "Профиль")
    async def profile(message: Message) -> None:
        user = message.from_user
        if user is None:
            await message.answer("Telegram не передал данные пользователя.")
            return
        await message.answer(f"Имя: {user.full_name}\nID: {user.id}")

    @dp.message(F.text == "Бросить кубик")
    async def dice(message: Message) -> None:
        await message.answer(f"Выпало: {roll_dice()}")

    @dp.message(F.text == "Таймер 5 сек")
    async def timer(message: Message) -> None:
        await message.answer(
            "Запустил фоновую задачу на 5 секунд! Пока ждём — можешь нажимать другие кнопки"
        )
        result = await run_async_task(5)
        await message.answer(result)

    @dp.message()
    async def unknown(message: Message) -> None:
        await message.answer("Выбери кнопку в меню или введи /help.", reply_markup=MENU)


async def main() -> None:
    load_dotenv()
    token = os.getenv("BOT_TOKEN")
    if not token or not token.strip():
        raise ValueError("Задай BOT_TOKEN в переменных окружения или в файле .env.")

    dp = Dispatcher()
    register_handlers(dp)
    async with Bot(token=token.strip()) as bot:
        await bot.delete_webhook(drop_pending_updates=True)
        print("Бот успешно запущен...")
        await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
