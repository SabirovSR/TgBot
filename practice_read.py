"""Проверь свой SELECT без Telegram командой python practice_read.py."""

import asyncio
import os
from pathlib import Path
from tempfile import TemporaryDirectory

from services.database import get_plan, init_db, save_plan
from services.questionnaire import StudyPlan


async def check() -> None:
    with TemporaryDirectory() as folder:
        os.environ["DB_PATH"] = str(Path(folder) / "practice.db")
        await init_db()
        first = StudyPlan("Миша", 15, "Игры")
        second = StudyPlan("Миша", 30, "Веб-разработка")
        await save_plan(101, first)
        await save_plan(103, second)
        await init_db()
        assert await get_plan(103) == second, "Нужна запись 103, проверь условие отбора"
        assert await get_plan(101) == first, "Нужна запись 101"
        assert await get_plan(999) is None, "Для пустого профиля верни None"
        await save_plan(101, second)
        assert await get_plan(101) == second, "Проверь обновление записи"
        print("Готово! Проверь кнопку «Профиль» и перезапусти бота.")


if __name__ == "__main__":
    try:
        asyncio.run(check())
    except NotImplementedError:
        raise SystemExit("Сначала выполни задание в services/database.py") from None
