# Теория: Урок 4 — HTTP-запросы и API

## Протокол HTTP

Когда ты вводишь адрес в браузере — браузер делает **HTTP-запрос** к серверу. Сервер отвечает.

**Метод GET** — запросить данные (нам нужен именно он для чтения расписания):
```
GET /api/rasp?group_id=1&date=2025-09-01 HTTP/1.1
Host: college.ru
```

**Ответ сервера:**
```
HTTP/1.1 200 OK
Content-Type: application/json

{"data": {...}}
```

**Коды ответа:**
- `200` — OK, всё хорошо
- `404` — не найдено
- `500` — ошибка на сервере
- `401` / `403` — нет прав

---

## JSON

JSON (JavaScript Object Notation) — текстовый формат данных. Python умеет работать с ним через встроенный модуль `json`.

```python
import json

# Строка JSON → словарь Python
text = '{"name": "ИП-23", "id": 42}'
data = json.loads(text)
print(data["name"])  # "ИП-23"

# Словарь Python → строка JSON
data = {"name": "ИП-23", "id": 42}
text = json.dumps(data, ensure_ascii=False, indent=2)
```

**Соответствие типов:**
| JSON | Python |
|------|--------|
| `{}` | `dict` |
| `[]` | `list` |
| `"строка"` | `str` |
| `42` | `int` |
| `3.14` | `float` |
| `true/false` | `True/False` |
| `null` | `None` |

---

## Библиотека httpx

`httpx` — современная замена популярной `requests`, с поддержкой async.

```python
import httpx

# Синхронный (для тестов)
with httpx.Client() as client:
    r = client.get("https://api.example.com/data", params={"key": "value"})
    print(r.status_code)  # 200
    print(r.json())       # dict

# Асинхронный (для бота)
async with httpx.AsyncClient() as client:
    r = await client.get("https://api.example.com/data")
    r.raise_for_status()  # вызывает исключение если статус != 2xx
    data = r.json()
```

**Параметры запроса** (`params` автоматически добавятся в URL):
```python
r = await client.get(
    "https://api.example.com/rasp",
    params={"group_id": 1, "date": "2025-09-01"},
)
# URL станет: https://api.example.com/rasp?group_id=1&date=2025-09-01
```

---

## Безопасный доступ к вложенным данным

API может вернуть неожиданную структуру или `null`. Защищайся от этого:

```python
data = response.json()

# ❌ Опасно — упадёт если data["data"] == None
lessons = data["data"]["rasp"]

# ✅ Безопасно
lessons = (data.get("data") or {}).get("rasp") or []
```

Цепочка `(... or {})` заменяет `None` на пустой словарь, так что следующий `.get()` не упадёт.

---

## dataclasses

`dataclass` — удобный способ создать класс-контейнер данных:

```python
from dataclasses import dataclass

@dataclass
class Group:
    id: int
    name: str
    kurs: int = 0  # значение по умолчанию

# Использование
g = Group(id=42, name="ИП-23", kurs=2)
print(g.name)  # "ИП-23"
print(g)       # Group(id=42, name='ИП-23', kurs=2)
```

Это чище чем просто словарь — понятно что за поля есть у объекта.

---

## Форматирование расписания

Для красивого вывода используем f-строки и Markdown (Telegram его поддерживает):

```python
def format_lesson(i: int, lesson: dict) -> str:
    start = lesson.get("начало", "")
    end = lesson.get("конец", "")
    subject = lesson.get("дисциплина", "")
    teacher = lesson.get("преподаватель", "")
    room = lesson.get("кабинет", "")
    return f"{i}) {start}–{end}  **{subject}**\n   {teacher} | {room}"
```

В aiogram для Markdown нужно передать `parse_mode="Markdown"`:
```python
await message.answer(text, parse_mode="Markdown")
```
