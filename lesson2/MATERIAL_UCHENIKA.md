# Урок 2 — Материал для ученика

## Что делаем сегодня

Разбираемся с фильтрами сообщений, учимся отвечать на обычный текст (не только команды), и добавляем красивые **кнопки Reply Keyboard** (те, что появляются внизу экрана).

---

## Фильтры в aiogram

В прошлом уроке мы использовали `@dp.message(CommandStart())` — это фильтр на команду /start.  
В aiogram есть разные фильтры:

```python
from aiogram.filters import Command
from aiogram import F

# Реагировать на команду /today
@dp.message(Command("today"))
async def cmd_today(message: Message): ...

# Реагировать на КОНКРЕТНЫЙ текст кнопки
@dp.message(F.text == "📅 Сегодня")
async def btn_today(message: Message): ...

# Реагировать на ЛЮБОЕ текстовое сообщение
@dp.message(F.text)
async def any_text(message: Message): ...
```

> **Важно:** Обработчики проверяются сверху вниз. Первый подходящий — побеждает. Ставь более конкретные фильтры выше.

---

## Reply Keyboard (кнопки внизу)

Это кнопки, которые появляются вместо клавиатуры телефона. Когда пользователь нажимает — в чат отправляется текст кнопки.

```python
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def main_menu() -> ReplyKeyboardMarkup:
    # Создаём кнопки
    btn_today = KeyboardButton(text="📅 Сегодня")
    btn_tomorrow = KeyboardButton(text="📅 Завтра")
    btn_week = KeyboardButton(text="📆 Неделя")
    btn_group = KeyboardButton(text="👥 Группа")

    # Раскладываем по рядам — каждый вложенный список это ряд
    keyboard = ReplyKeyboardMarkup(
        keyboard=[
            [btn_today, btn_tomorrow],
            [btn_week, btn_group],
        ],
        resize_keyboard=True  # Кнопки компактного размера
    )
    return keyboard
```

Отправить сообщение с клавиатурой:
```python
await message.answer("Выбери действие:", reply_markup=main_menu())
```

---

## Код для урока: `bot.py`

```python
import asyncio
import os
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from dotenv import load_dotenv

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# --- Тексты кнопок (храним в константах, чтобы не путаться) ---
BTN_TODAY = "📅 Сегодня"
BTN_TOMORROW = "📅 Завтра"
BTN_WEEK = "📆 Неделя"
BTN_GROUP = "👥 Группа"


# --- Функция создания клавиатуры ---
def main_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_TODAY), KeyboardButton(text=BTN_TOMORROW)],
            [KeyboardButton(text=BTN_WEEK), KeyboardButton(text=BTN_GROUP)],
        ],
        resize_keyboard=True,
    )


# --- Обработчики ---

@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "Привет! Я бот расписания колледжа 🎓\n"
        "Нажми кнопку ниже, чтобы выбрать действие.",
        reply_markup=main_menu(),
    )


@dp.message(Command("help"))
async def help_cmd(message: Message):
    await message.answer(
        "Кнопки:\n"
        f"• {BTN_TODAY} — расписание на сегодня\n"
        f"• {BTN_TOMORROW} — расписание на завтра\n"
        f"• {BTN_WEEK} — расписание на неделю\n"
        f"• {BTN_GROUP} — выбрать группу",
        reply_markup=main_menu(),
    )


# Обработчики кнопок
@dp.message(F.text == BTN_TODAY)
async def btn_today(message: Message):
    await message.answer("📅 Расписание на сегодня: (скоро будет здесь)", reply_markup=main_menu())


@dp.message(F.text == BTN_TOMORROW)
async def btn_tomorrow(message: Message):
    await message.answer("📅 Расписание на завтра: (скоро будет здесь)", reply_markup=main_menu())


@dp.message(F.text == BTN_WEEK)
async def btn_week(message: Message):
    await message.answer("📆 Расписание на неделю: (скоро будет здесь)", reply_markup=main_menu())


@dp.message(F.text == BTN_GROUP)
async def btn_group(message: Message):
    await message.answer("👥 Выбор группы: (скоро будет здесь)", reply_markup=main_menu())


# Любое другое сообщение
@dp.message(F.text)
async def unknown(message: Message):
    await message.answer("Не понял тебя. Используй кнопки внизу 👇", reply_markup=main_menu())


async def main():
    print("Бот запущен...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
```

---

## Разбор: почему `BTN_TODAY = "📅 Сегодня"` — хорошая идея

Если написать текст кнопки прямо в двух местах (`reply_markup` и в фильтре), легко допустить опечатку и обработчик перестанет срабатывать. Константа решает эту проблему.

```python
# ❌ Плохо — риск опечатки
KeyboardButton(text="📅 Сегодня")  # в клавиатуре
F.text == "📅Сегодня"              # в фильтре (пробел пропущен!)

# ✅ Хорошо — одна константа
BTN_TODAY = "📅 Сегодня"
KeyboardButton(text=BTN_TODAY)
F.text == BTN_TODAY
```

---

## Домашнее задание

1. Добавь кнопку **"✍️ Разработчику"** в клавиатуру (в отдельный ряд внизу)
2. По нажатию этой кнопки бот отвечает: `"Пиши сюда свои пожелания!"`
3. Добавь команду `/menu` которая отправляет клавиатуру заново (полезно если пользователь случайно убрал кнопки)
