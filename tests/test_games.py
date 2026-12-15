from unittest import TestCase

from services import get_welcome_text
from services.games import choose_move, flip_coin, game_result, roll_dice


class GameTests(TestCase):
    def test_welcome_includes_name(self) -> None:
        self.assertIn("Миша", get_welcome_text("Миша"))

    def test_random_choices(self) -> None:
        # Заранее неизвестно, что выпадет, зато известны все допустимые ответы.
        for _ in range(100):
            self.assertIn(roll_dice(), range(1, 7))
            self.assertIn(flip_coin(), ("Орёл", "Решка"))
            self.assertIn(choose_move(), ("rock", "scissors", "paper"))

    def test_all_nine_rounds(self) -> None:
        # Строка задаёт ход игрока, столбец — ход бота.
        win, draw, loss = "🏆 Ты победил!", "🤝 Ничья!", "🤖 Бот победил!"
        moves = ("rock", "scissors", "paper")
        expected = (
            (draw, win, loss),
            (loss, draw, win),
            (win, loss, draw),
        )
        for row, player in enumerate(moves):
            for column, computer in enumerate(moves):
                # subTest покажет, для какой именно пары ходов произошла ошибка.
                with self.subTest(player=player, computer=computer):
                    self.assertEqual(game_result(player, computer), expected[row][column])
