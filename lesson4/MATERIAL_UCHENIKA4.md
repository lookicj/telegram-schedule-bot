# Урок 4 — Материал для ученика

## Что делаем сегодня

Учимся делать HTTP-запросы к API колледжа, получать расписание и разбирать ответ.

---

## Что такое HTTP и API

**HTTP** — протокол передачи данных в интернете. Браузер запрашивает страницу → сервер отвечает.

**API** (Application Programming Interface) — это интерфейс, через который программы общаются друг с другом. Мы будем делать запросы к серверу колледжа и получать расписание в формате **JSON**.

**JSON** — это формат данных:
```json
{
  "data": {
    "rasp": [
      {"дата": "2025-09-01", "начало": "08:00", "конец": "09:30", "дисциплина": "Математика"}
    ]
  }
}
```

---

## Установка httpx

```bash
pip install httpx
```

`httpx` — современная библиотека для HTTP-запросов с поддержкой async.

---

## Файл `erp_client.py` — клиент для API

Создай файл `erp_client.py`:

```python
import httpx
from dataclasses import dataclass


# Описание одной группы
@dataclass
class Group:
    id: int
    name: str


class ErpClient:
    """Клиент для работы с API расписания колледжа."""

    BASE_URL = "https://ваш-сервер-колледжа.ru"  # замените на реальный URL

    def __init__(self):
        # Создаём асинхронный HTTP-клиент с таймаутом 30 секунд
        self._client = httpx.AsyncClient(timeout=30.0)

    async def aclose(self):
        """Закрыть клиент (вызвать при остановке бота)."""
        await self._client.aclose()

    async def get_groups(self, year: str = "2025-2026") -> list[Group]:
        """Получить список всех групп за учебный год."""
        response = await self._client.get(
            f"{self.BASE_URL}/api/groups",
            params={"year": year},
        )
        response.raise_for_status()  # выбросить ошибку если статус не 200
        data = response.json()

        groups = []
        for item in data.get("data", []):
            groups.append(Group(
                id=item["id"],
                name=item["name"],
            ))
        return groups

    async def get_schedule(self, group_id: int, date: str) -> dict:
        """
        Получить расписание для группы на дату (или неделю).
        date — строка вида '2025-09-01'
        """
        response = await self._client.get(
            f"{self.BASE_URL}/api/rasp",
            params={"group_id": group_id, "date": date},
        )
        response.raise_for_status()
        return response.json()
```

---

## Работа с реальным API

> **Примечание:** В этом уроке мы работаем с тестовыми данными. Реальные URL и параметры API вашего колледжа преподаватель покажет отдельно.

Посмотрим как выглядит ответ API с расписанием:

```python
# Тестовый скрипт для проверки API (запустить отдельно)
import asyncio
import httpx

async def test():
    async with httpx.AsyncClient() as client:
        r = await client.get("https://ваш-api/rasp", params={"group_id": 1, "date": "2025-09-01"})
        print(r.status_code)
        import json
        print(json.dumps(r.json(), ensure_ascii=False, indent=2))

asyncio.run(test())
```

---

## Разбор JSON ответа

Предположим API возвращает:
```json
{
  "data": {
    "rasp": [
      {
        "дата": "2025-09-01",
        "начало": "08:00",
        "конец": "09:30",
        "дисциплина": "Математика",
        "преподаватель": "Иванов И.И.",
        "кабинет": "301"
      },
      {
        "дата": "2025-09-01",
        "начало": "09:45",
        "конец": "11:15",
        "дисциплина": "Физика",
        "преподаватель": "Петров П.П.",
        "кабинет": "201"
      }
    ]
  }
}
```

Как получить уроки из этого ответа:

```python
response_data = await erp.get_schedule(group_id=1, date="2025-09-01")

# Безопасно извлекаем список уроков (с защитой от None)
lessons = (response_data.get("data") or {}).get("rasp") or []

# Фильтруем только нужную дату
day = "2025-09-01"
todays_lessons = [l for l in lessons if str(l.get("дата", ""))[:10] == day]

# Сортируем по времени начала
todays_lessons.sort(key=lambda x: x.get("начало", ""))

# Форматируем текст
lines = [f"📅 Расписание на {day}:"]
for i, lesson in enumerate(todays_lessons, 1):
    lines.append(
        f"{i}) {lesson['начало']}–{lesson['конец']} — {lesson['дисциплина']}\n"
        f"   {lesson['преподаватель']} | {lesson['кабинет']}"
    )

text = "\n".join(lines) if todays_lessons else "🎉 Занятий нет!"
```

---

## Домашнее задание

1. Запусти тестовый скрипт, изучи что возвращает реальный API
2. Напиши функцию `format_day(date, lessons)` которая принимает дату и список уроков и возвращает красивую строку
3. Подключи `ErpClient` к боту: при нажатии "Сегодня" запросить и показать расписание группы пользователя
