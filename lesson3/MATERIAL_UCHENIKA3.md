# Урок 3 — Материал для ученика

## Что делаем сегодня

Учимся работать с **базой данных SQLite**. Сохраняем информацию о пользователях — какую группу выбрал каждый.

---

## Зачем нужна база данных?

Бот обрабатывает запросы в памяти. Если перезапустить бота — всё забудется.  
База данных позволяет **сохранять данные между запусками**.

В нашем проекте нужно помнить:
- Какую группу выбрал пользователь
- Хочет ли он получать уведомления

Мы используем **SQLite** — простая база данных в одном файле, встроена в Python.

---

## Установка

```bash
pip install aiosqlite
```

`aiosqlite` — это асинхронная обёртка над стандартным `sqlite3`. Нужна для aiogram (у нас async).

---

## Структура базы данных

База данных состоит из **таблиц** (как Excel-листы). Создадим две:

**Таблица `users`** — хранит информацию о каждом пользователе:
| tg_id | group_name | created_at |
|-------|-----------|------------|
| 123456 | ИП-23 | 2025-09-01 |
| 789012 | ЭК-22 | 2025-09-02 |

**Таблица `groups`** — список всех групп колледжа (заполним позже из API).

---

## Файл `db.py`

Создай отдельный файл `db.py` рядом с `bot.py`:

```python
import aiosqlite
from datetime import datetime, timezone


def utcnow() -> str:
    """Возвращает текущее время UTC в виде строки."""
    return datetime.now(timezone.utc).isoformat()


# SQL для создания таблиц (выполняется при первом запуске)
SCHEMA = """
create table if not exists users (
    tg_id integer primary key,
    group_name text,
    created_at text not null,
    updated_at text not null
);
"""


class DB:
    """Класс для работы с базой данных."""

    def __init__(self, path: str):
        self.path = path
        self.conn = None  # соединение откроем позже

    async def open(self):
        """Открыть соединение и создать таблицы если их нет."""
        self.conn = await aiosqlite.connect(self.path)
        self.conn.row_factory = aiosqlite.Row  # строки как dict
        await self.conn.executescript(SCHEMA)
        await self.conn.commit()
        print(f"База данных открыта: {self.path}")

    async def close(self):
        """Закрыть соединение."""
        if self.conn:
            await self.conn.close()

    async def ensure_user(self, tg_id: int):
        """Создать запись пользователя если её нет."""
        now = utcnow()
        await self.conn.execute(
            """
            insert into users(tg_id, group_name, created_at, updated_at)
            values(?, NULL, ?, ?)
            on conflict(tg_id) do update set updated_at=?
            """,
            (tg_id, now, now, now),
        )
        await self.conn.commit()

    async def set_group(self, tg_id: int, group_name: str):
        """Сохранить выбранную группу пользователя."""
        await self.conn.execute(
            "update users set group_name=?, updated_at=? where tg_id=?",
            (group_name, utcnow(), tg_id),
        )
        await self.conn.commit()

    async def get_group(self, tg_id: int) -> str | None:
        """Получить группу пользователя (или None если не выбрана)."""
        cur = await self.conn.execute(
            "select group_name from users where tg_id=?",
            (tg_id,),
        )
        row = await cur.fetchone()
        if row:
            return row["group_name"]
        return None
```

---

## Обновлённый `bot.py`

```python
import asyncio
import os
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from dotenv import load_dotenv

from db import DB  # импортируем наш класс

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
DB_PATH = os.getenv("DB_PATH", "bot.db")  # путь к файлу БД

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
db = DB(DB_PATH)  # создаём объект базы данных

BTN_TODAY    = "📅 Сегодня"
BTN_TOMORROW = "📅 Завтра"
BTN_WEEK     = "📆 Неделя"
BTN_GROUP    = "👥 Группа"
BTN_ME       = "🙋 Моя группа"


def main_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_TODAY), KeyboardButton(text=BTN_TOMORROW)],
            [KeyboardButton(text=BTN_WEEK), KeyboardButton(text=BTN_GROUP)],
            [KeyboardButton(text=BTN_ME)],
        ],
        resize_keyboard=True,
    )


@dp.message(CommandStart())
async def start(message: Message):
    await db.ensure_user(message.from_user.id)
    await message.answer("Привет! Я бот расписания 🎓", reply_markup=main_menu())


@dp.message(F.text == BTN_GROUP)
async def btn_group(message: Message):
    await db.ensure_user(message.from_user.id)
    await message.answer(
        "Напиши команду: /setgroup ИП-23\n"
        "(введи точное название своей группы)",
        reply_markup=main_menu(),
    )


@dp.message(Command("setgroup"))
async def set_group_cmd(message: Message):
    await db.ensure_user(message.from_user.id)
    # Получаем текст после команды: "/setgroup ИП-23" → "ИП-23"
    parts = (message.text or "").split(maxsplit=1)
    if len(parts) < 2:
        await message.answer("Напиши так: /setgroup ИП-23", reply_markup=main_menu())
        return
    group_name = parts[1].strip()
    await db.set_group(message.from_user.id, group_name)
    await message.answer(f"✅ Сохранено! Твоя группа: {group_name}", reply_markup=main_menu())


@dp.message(F.text == BTN_ME)
async def btn_me(message: Message):
    await db.ensure_user(message.from_user.id)
    group = await db.get_group(message.from_user.id)
    if group:
        await message.answer(f"Твоя группа: {group}", reply_markup=main_menu())
    else:
        await message.answer("Группа не выбрана. Нажми 👥 Группа", reply_markup=main_menu())


@dp.message(F.text.in_({BTN_TODAY, BTN_TOMORROW, BTN_WEEK}))
async def schedule_stub(message: Message):
    group = await db.get_group(message.from_user.id)
    if not group:
        await message.answer("Сначала выбери группу: нажми 👥 Группа", reply_markup=main_menu())
        return
    await message.answer(f"Расписание для группы {group}: (скоро будет здесь)", reply_markup=main_menu())


@dp.message(F.text)
async def unknown(message: Message):
    await message.answer("Используй кнопки внизу 👇", reply_markup=main_menu())


async def main():
    await db.open()  # сначала открываем БД
    try:
        print("Бот запущен...")
        await dp.start_polling(bot)
    finally:
        await db.close()  # закрываем БД при остановке
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(main())
```

---

## Что нового в коде

| Новое | Что делает |
|-------|-----------|
| `from db import DB` | Импортируем класс из нашего файла |
| `db = DB(DB_PATH)` | Создаём объект (файл БД ещё не открыт) |
| `await db.open()` | Открываем соединение в `main()` |
| `await db.ensure_user(...)` | Регистрируем пользователя (если первый раз) |
| `F.text.in_({...})` | Фильтр: текст входит в множество |
| `try/finally` | Гарантируем закрытие БД даже при ошибке |

---

## Домашнее задание

1. Добавь команду `/me` — работает как кнопка "Моя группа"
2. Добавь в таблицу `users` колонку `notify` (0 или 1) — хочет ли уведомления (пока всегда 0)
3. Посмотри файл `bot.db` через программу [DB Browser for SQLite](https://sqlitebrowser.org/) — убедись что данные сохраняются
