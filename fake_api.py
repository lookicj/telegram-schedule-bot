import json
from dataclasses import dataclass


@dataclass(frozen=True)
class GroupItem:
    """Описание одной группы. frozen=True — нельзя изменить после создания."""
    id: int
    name: str
    kurs: int | None
    facul: str | None


class FakeErpClient:
    """
    Заглушка вместо настоящего ErpClient.
    Читает данные из fake_response.json вместо запросов к API.
    """

    def __init__(self):
        # Список тестовых групп — несколько штук для проверки поиска
        self._groups = [
            GroupItem(id=1001, name="ИП-23",  kurs=2, facul="Информационные технологии"),
            GroupItem(id=1002, name="ИП-22",  kurs=3, facul="Информационные технологии"),
            GroupItem(id=1003, name="ЭК-23",  kurs=2, facul="Экономика"),
            GroupItem(id=1004, name="ЭК-22",  kurs=3, facul="Экономика"),
            GroupItem(id=1005, name="МЕН-23", kurs=2, facul="Менеджмент"),
        ]

    async def aclose(self):
        """Метод закрытия — у настоящего клиента закрывает HTTP-сессию."""
        pass  # нам закрывать нечего, но метод должен существовать

    async def get_group_list(self, year: str) -> list[GroupItem]:
        """
        Возвращает список всех групп.
        year — учебный год, например "2025-2026" (у нас игнорируется).
        """
        print(f"[FakeAPI] get_group_list(year={year!r}) → {len(self._groups)} групп")
        return self._groups

    async def get_rasp(self, group_id: int, sdate: str) -> dict:
        """
        Возвращает расписание для группы.
        group_id — id группы, sdate — дата начала в формате "YYYY-MM-DD".
        У нас всегда возвращаем содержимое fake_response.json.
        """
        print(f"[FakeAPI] get_rasp(group_id={group_id}, sdate={sdate!r})")

        # Открываем JSON-файл и читаем его
        with open("fake_response.json", "r", encoding="utf-8") as f:
            data = json.load(f)

        # Возвращаем словарь — такой же структуры как у настоящего API
        return data