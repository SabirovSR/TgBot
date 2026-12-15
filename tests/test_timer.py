from unittest import IsolatedAsyncioTestCase
from unittest.mock import patch

from services.timer import DURATIONS, run_async_task


class TimerTests(IsolatedAsyncioTestCase):
    async def test_default_timer(self) -> None:
        # Подменяем ожидание. Тест проверит вызов await, не тратя пять секунд.
        with patch("services.timer.asyncio.sleep") as sleep:
            result = await run_async_task()
        sleep.assert_awaited_once_with(5)
        self.assertIn("5", result)

    async def test_menu_durations(self) -> None:
        for seconds in DURATIONS:
            with self.subTest(seconds=seconds):
                with patch("services.timer.asyncio.sleep") as sleep:
                    result = await run_async_task(seconds)
                sleep.assert_awaited_once_with(seconds)
                self.assertIn(str(seconds), result)

    async def test_zero_seconds(self) -> None:
        self.assertIn("0", await run_async_task(0))
