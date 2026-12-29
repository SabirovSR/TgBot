import asyncio
import os

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import SimpleEventIsolation
from aiohttp import web
from dotenv import load_dotenv

from bot_profile import configure_profile
from handlers import common, fallback, games, profile, questionnaire, timer
from services.database import init_db
from webhook import create_webhook_app


def create_dispatcher() -> Dispatcher:
    # Dispatcher принимает события Telegram и ищет подходящий обработчик.
    # Router объединяет обработчики одной темы, например всех игр.
    # По умолчанию Dispatcher хранит состояния в оперативной памяти (MemoryStorage).
    # Два быстрых нажатия одного человека обрабатываем по очереди. Иначе
    # отмена могла бы очистить черновик, пока «Сохранить» ждёт ответа SQLite.
    dp = Dispatcher(events_isolation=SimpleEventIsolation())
    # Startup вызывается и при polling, и при webhook до приёма обновлений.
    dp.startup.register(init_db)
    # Поиск заканчивается на первом совпадении. Если поставить fallback первым,
    # его обработчик без фильтра перехватит даже команду /start.
    dp.include_routers(
        common.router,
        questionnaire.router,
        profile.router,
        games.router,
        timer.router,
        fallback.router,
    )
    return dp


async def announce_polling() -> None:
    print("Бот успешно запущен... Режим polling.")


async def poll(bot: Bot, dp: Dispatcher) -> None:
    async with bot:
        await configure_profile(bot)
        await bot.delete_webhook(drop_pending_updates=False)
        dp.startup.register(announce_polling)
        await dp.start_polling(bot)


def main() -> None:
    load_dotenv()
    token = os.getenv("BOT_TOKEN")
    if not token or not token.strip():
        raise ValueError("Задай BOT_TOKEN в переменных окружения или в файле .env.")

    dp = create_dispatcher()
    bot = Bot(token=token.strip())
    mode = os.getenv("BOT_MODE", "polling").strip().lower()
    if mode == "webhook":
        app = create_webhook_app(bot, dp, os.getenv("WEBHOOK_URL", "").strip())
        web.run_app(app, host="0.0.0.0", port=8080, access_log=None)
    elif mode == "polling":
        asyncio.run(poll(bot, dp))
    else:
        raise ValueError("BOT_MODE должен быть polling или webhook.")


if __name__ == "__main__":
    main()
