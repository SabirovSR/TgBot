"""Правила анкеты. Этот модуль можно тестировать без Telegram."""

from dataclasses import dataclass


# Практика на уроке: добавь свою пару «ключ — подпись» и проверь новую кнопку.
TOPICS = {
    "games": "Игры",
    "bots": "Telegram-боты",
    "web": "Веб-разработка",
    "data": "База данных"
}


@dataclass(frozen=True)
class StudyPlan:
    """Готовая анкета появляется только после подтверждения."""

    nickname: str
    minutes: int
    topic: str

    def summary(self) -> str:
        return (
            f"Ник: {self.nickname}\n"
            f"Время на занятие: {self.minutes} мин.\n"
            f"Тема: {self.topic}"
        )


# У каждого пользователя свой ключ. На следующем уроке перенесём данные в SQLite.
# Сейчас перезапуск процесса очищает и этот словарь, и незавершённые диалоги.
plans: dict[int, StudyPlan] = {}


def parse_nickname(text: str | None) -> str | None:
    # У фото и стикера text равен None. Убираем лишние пробелы и переводы строк.
    nickname = " ".join((text or "").split())
    if not 2 <= len(nickname) <= 24 or nickname.startswith("/"):
        return None
    return nickname


def parse_minutes(text: str | None) -> int | None:
    # Проверяем строку до int(), чтобы «полчаса» не вызвало ValueError.
    value = (text or "").strip()
    if not value.isdecimal() or len(value) > 3:
        return None
    minutes = int(value)
    if 5 <= minutes <= 120:
        return minutes
    return None
