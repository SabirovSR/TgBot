import hmac
from urllib.parse import urlsplit

from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application

from bot_profile import configure_profile


async def health(request: web.Request) -> web.Response:
    return web.Response(text="ok")


def create_webhook_app(bot: Bot, dp: Dispatcher, url: str) -> web.Application:
    target = urlsplit(url)
    if target.scheme != "https" or not target.hostname or target.path in ("", "/", "/health") or target.query or target.fragment or target.username:
        raise ValueError("Укажи WEBHOOK_URL в формате https://домен/telegram/webhook.")

    # Отдельный стабильный секрет для каждого бота, пригодный и при пересборке.
    secret = hmac.digest(bot.token.encode(), b"telegram-webhook-v1", "sha256").hex()

    async def on_startup() -> None:
        await configure_profile(bot)
        # Роутеры уже подключены. Теперь в списке есть и message, и callback_query.
        await bot.set_webhook(
            url, secret_token=secret, allowed_updates=dp.resolve_used_update_types()
        )
        print("Бот успешно запущен... Режим webhook.")

    app = web.Application()
    app.router.add_get("/health", health)
    # Сразу подтверждаем HTTP-запрос Telegram, даже если обработчик ждёт 30 секунд.
    # Нажатие самой кнопки подтверждается отдельно через callback.answer().
    handler = SimpleRequestHandler(dp, bot, secret_token=secret, handle_in_background=True)
    handler.register(app, path=target.path)
    dp.startup.register(on_startup)
    setup_application(app, dp, bot=bot)
    return app
