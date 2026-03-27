# Урок 1 — Материал для ученика

## Что делаем сегодня

Сегодня мы:
1. Узнаем как работают Telegram-боты
2. Зарегистрируем своего первого бота
3. Напишем бота, который умеет отвечать на команду /start

---

## Шаг 1: Регистрируем бота

1. Открой Telegram, найди бота **@BotFather**
2. Напиши `/newbot`
3. Придумай **имя** бота (может быть любым, например `Расписание Колледжа`)
4. Придумай **username** (должен заканчиваться на `bot`, например `my_schedule_bot`)
5. Скопируй и сохрани **токен** — он выглядит примерно так:
   ```
   1234567890:ABCdefGHIjklMNOpqrSTUvwxYZ
   ```
   ⚠️ Никому не показывай токен!

---

## Шаг 2: Создаём проект

Открой терминал и выполни по очереди:

```bash
# Создаём папку
mkdir schedule_bot
cd schedule_bot

# Создаём виртуальное окружение (изолированная среда для пакетов)
python -m venv venv

# Активируем (Windows)
venv\Scripts\activate

# Активируем (Mac/Linux)
source venv/bin/activate

# Устанавливаем нужные библиотеки
pip install aiogram python-dotenv
```

> **Подсказка:** Виртуальное окружение — это как отдельная «коробка» с пакетами именно для этого проекта. Это хорошая практика, чтобы разные проекты не мешали друг другу.

---

## Шаг 3: Создаём файлы

### Файл `.env` (секрет)
Создай файл `.env` в папке `schedule_bot` и вставь туда свой токен:
```
BOT_TOKEN=сюда_вставь_свой_токен
```

### Файл `.gitignore`
Создай файл `.gitignore`:
```
.env
venv/
__pycache__/
```

### Файл `bot.py` (основной код)

```python
import asyncio
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart, Command
from aiogram.types import Message
from dotenv import load_dotenv
import os

# Загружаем переменные из .env файла
load_dotenv()

# Берём токен из переменной окружения
BOT_TOKEN = os.getenv("BOT_TOKEN")

# Создаём объекты бота и диспетчера
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


# Обработчик команды /start
# Когда пользователь пишет /start — вызывается эта функция
@dp.message(CommandStart())
async def start_handler(message: Message):
    await message.answer("Привет! Я бот расписания колледжа 🎓")


# Обработчик команды /help
@dp.message(Command("help"))
async def help_handler(message: Message):
    await message.answer("Я пока умею только здороваться. Скоро научусь большему!")


# Главная функция — запускает бота
async def main():
    print("Бот запущен...")
    await dp.start_polling(bot)


# Точка входа
if __name__ == "__main__":
    asyncio.run(main())
```

---

## Шаг 4: Запускаем

```bash
python bot.py
```

Если всё правильно, увидишь: `Бот запущен...`

Открой Telegram, найди своего бота и напиши `/start`. Он должен ответить!

---

## Разбор кода

| Строка | Что делает |
|--------|-----------|
| `load_dotenv()` | Читает `.env` файл и загружает переменные |
| `os.getenv("BOT_TOKEN")` | Получает значение переменной `BOT_TOKEN` |
| `Bot(token=...)` | Создаёт объект бота, который умеет отправлять запросы к Telegram |
| `Dispatcher()` | Диспетчер — «мозг» бота, который распределяет сообщения по обработчикам |
| `@dp.message(CommandStart())` | Декоратор: «запускай следующую функцию, когда придёт команда /start» |
| `async def` | Асинхронная функция — нужна для aiogram |
| `await message.answer(...)` | Отправляет ответное сообщение пользователю |
| `dp.start_polling(bot)` | Запускает цикл получения обновлений от Telegram |

---

## Домашнее задание

1. **Добавь команду `/hello`** — бот должен отвечать:  
   `"Привет, [имя пользователя]!"` (используй `message.from_user.first_name`)

2. **Добавь команду `/info`** — бот рассказывает о себе:  
   `"Я бот расписания. Версия 0.1. Пока в разработке."`

> **Подсказка для задания 1:**
> ```python
> name = message.from_user.first_name
> await message.answer(f"Привет, {name}!")
> ```

---

## Частые ошибки

| Ошибка | Причина | Решение |
|--------|---------|---------|
| `RuntimeError: BOT_TOKEN is required` | Нет файла .env или токен не вставлен | Проверь файл .env |
| `Unauthorized` | Неверный токен | Скопируй токен ещё раз из BotFather |
| Бот не отвечает | Уже запущен второй экземпляр бота | Останови другой процесс |
