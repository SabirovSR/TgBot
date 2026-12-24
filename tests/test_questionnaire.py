from unittest import TestCase

from services.questionnaire import StudyPlan, parse_minutes, parse_nickname


class QuestionnaireTests(TestCase):
    def test_nickname(self) -> None:
        self.assertEqual(parse_nickname("  Кот  в сапогах "), "Кот в сапогах")
        for value in (None, " ", "я", "/start", "я" * 25):
            with self.subTest(value=value):
                self.assertIsNone(parse_nickname(value))

    def test_minutes_boundaries(self) -> None:
        self.assertEqual(parse_minutes(" 5 "), 5)
        self.assertEqual(parse_minutes("120"), 120)
        for value in (None, "", "4", "121", "-15", "1.5", "полчаса", "²", "9" * 4000):
            with self.subTest(value=value):
                self.assertIsNone(parse_minutes(value))

    def test_same_message_has_two_meanings(self) -> None:
        self.assertEqual(parse_nickname("15"), "15")
        self.assertEqual(parse_minutes("15"), 15)

    def test_summary(self) -> None:
        text = StudyPlan("Миша", 30, "Игры").summary()
        for part in ("Миша", "30 мин.", "Игры"):
            self.assertIn(part, text)
