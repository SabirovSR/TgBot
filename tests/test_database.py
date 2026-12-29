"""Каждый тест получает новый файл. Личная база бота остаётся нетронутой."""

import os
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import IsolatedAsyncioTestCase
from unittest.mock import patch

from services.database import init_db, save_plan
from services.questionnaire import StudyPlan


class DatabaseTests(IsolatedAsyncioTestCase):
    async def asyncSetUp(self) -> None:
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "data" / "test.db"
        self.enterContext(patch.dict(os.environ, DB_PATH=str(self.path)))
        await init_db()

    def rows(self) -> list[tuple]:
        # Независимая проверка записи. Открываем файл заново, как при рестарте.
        db = sqlite3.connect(self.path)
        try:
            return db.execute("SELECT * FROM plans ORDER BY user_id").fetchall()
        finally:
            db.close()

    async def test_same_nickname_different_users(self) -> None:
        await save_plan(101, StudyPlan("Миша", 15, "Игры"))
        await save_plan(103, StudyPlan("Миша", 30, "Веб-разработка"))
        await init_db()
        self.assertEqual(self.rows(), [
            (101, "Миша", 15, "Игры", None),
            (103, "Миша", 30, "Веб-разработка", None),
        ])

    async def test_edit_preserves_goal_without_fourth_question(self) -> None:
        db = sqlite3.connect(self.path)
        try:
            db.execute("INSERT INTO plans VALUES (7, 'Кот', 15, 'Игры', 'Сделать RPG')")
            db.commit()
        finally:
            db.close()
        await save_plan(7, StudyPlan("O'Neil", 45, "Игры"))
        self.assertEqual(self.rows(), [(7, "O'Neil", 45, "Игры", "Сделать RPG")])

    async def test_failed_edit_preserves_plan(self) -> None:
        await save_plan(99, StudyPlan("Саша", 20, "Игры"))
        with self.assertRaises(sqlite3.IntegrityError):
            await save_plan(99, StudyPlan("Саша", 0, "Игры"))
        self.assertEqual(self.rows()[0][2], 20)
