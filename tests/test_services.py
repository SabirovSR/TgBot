from unittest import IsolatedAsyncioTestCase, TestCase
from unittest.mock import patch

from services import get_welcome_text, roll_dice, run_async_task


class ServiceTests(TestCase):
    def test_welcome_includes_name(self) -> None:
        self.assertIn("Миша", get_welcome_text("Миша"))

    def test_dice_range(self) -> None:
        for _ in range(100):
            self.assertIn(roll_dice(), range(1, 7))


class TimerTests(IsolatedAsyncioTestCase):
    async def test_default_timer(self) -> None:
        with patch("services.asyncio.sleep") as sleep:
            result = await run_async_task()
        sleep.assert_awaited_once_with(5)
        self.assertIn("5", result)

    async def test_zero_seconds(self) -> None:
        self.assertIn("0", await run_async_task(0))
