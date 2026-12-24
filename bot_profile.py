from pathlib import Path

from aiogram import Bot
from aiogram.types import BotCommand, FSInputFile, InputProfilePhotoStatic, MenuButtonCommands


NAME = "Миша · Учебный бот"
DESCRIPTION = (
    "Открой /start, чтобы бросить кубик, подкинуть монету или сыграть в камень, "
    "ножницы, бумагу. Запусти таймер и попробуй сыграть ещё раз, пока он идёт."
)
SHORT_DESCRIPTION = "Учебный бот для знакомства с асинхронным Python."
COMMANDS = [
    BotCommand(command="start", description="Открыть главное меню"),
    BotCommand(command="form", description="Заполнить анкету"),
    BotCommand(command="cancel", description="Отменить заполнение анкеты"),
    BotCommand(command="help", description="Показать подсказку"),
]
PHOTO = Path(__file__).with_name("assets") / "avatar.jpg"


async def configure_profile(bot: Bot) -> None:
    """Сверяем профиль по умолчанию с настройками в репозитории."""
    if (await bot.get_my_name()).name != NAME:
        await bot.set_my_name(name=NAME)
    if (await bot.get_my_description()).description != DESCRIPTION:
        await bot.set_my_description(description=DESCRIPTION)
    if (await bot.get_my_short_description()).short_description != SHORT_DESCRIPTION:
        await bot.set_my_short_description(short_description=SHORT_DESCRIPTION)
    if await bot.get_my_commands() != COMMANDS:
        await bot.set_my_commands(commands=COMMANDS)
    if not isinstance(await bot.get_chat_menu_button(), MenuButtonCommands):
        await bot.set_chat_menu_button(menu_button=MenuButtonCommands())
    if PHOTO.is_file():
        await bot.set_my_profile_photo(photo=InputProfilePhotoStatic(photo=FSInputFile(PHOTO)))
