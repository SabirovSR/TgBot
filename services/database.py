"""Урок 4. Здесь живут операции с файлом SQLite. Telegram этому модулю не нужен."""

import os
from pathlib import Path

import aiosqlite

from services.questionnaire import StudyPlan


def database_path() -> Path:
    # Читаем настройку при вызове, когда main уже загрузил .env.
    # В Docker рабочий каталог /app, а к /app/data подключён отдельный том.
    return Path(os.getenv("DB_PATH") or "data/plans.db")


async def init_db() -> None:
    """Создаём каталог и таблицу при старте. Старые строки остаются на месте."""
    path = database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    async with aiosqlite.connect(path) as db:
        # user_id — тот же ключ, по которому мы искали план в словаре.
        # PRIMARY KEY допускает только одну строку с данным ID.
        # У анкеты из трёх вопросов цель может отсутствовать (NULL).
        await db.execute("""
            CREATE TABLE IF NOT EXISTS plans (
                user_id INTEGER PRIMARY KEY,
                nickname TEXT NOT NULL,
                minutes INTEGER NOT NULL CHECK (minutes BETWEEN 5 AND 120),
                topic TEXT NOT NULL,
                goal TEXT
            )
        """)
        await db.commit()


async def save_plan(user_id: int, plan: StudyPlan) -> None:
    """Записываем только подтверждённый план. Повторное сохранение обновляет строку."""
    # Вариант анкеты без четвёртого вопроса передаёт None вместо цели.
    goal = getattr(plan, "goal", None)
    values = (user_id, plan.nickname, plan.minutes, plan.topic, goal)
    async with aiosqlite.connect(database_path()) as db:
        # Значения передаём отдельно от SQL вместо каждого знака ? по порядку.
        # Если ID уже есть, excluded содержит предложенные новые ответы.
        # COALESCE берёт первое непустое (не NULL) значение. Так короткая
        # анкета не стирает цель, которую раньше записала полная версия.
        await db.execute("""
            INSERT INTO plans (user_id, nickname, minutes, topic, goal)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                nickname = excluded.nickname,
                minutes = excluded.minutes,
                topic = excluded.topic,
                goal = COALESCE(excluded.goal, plans.goal)
        """, values)
        # Только после commit сообщаем пользователю об успешном сохранении.
        await db.commit()


async def get_plan(user_id: int) -> StudyPlan | None:
    """Практика. Верни план одного пользователя или None, если строки нет."""
    # TODO 1. Открой соединение по образцу save_plan.
    # TODO 2. Выбери поля в порядке StudyPlan. Передай ID отдельно как (user_id,).
    # TODO 3. Получи одну строку через await cursor.fetchone().
    # TODO 4. Проверь отсутствие строки, затем собери StudyPlan из ответов.
    raise NotImplementedError("Здесь будет твой запрос SELECT")
