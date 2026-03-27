# Теория: Урок 2 — Фильтры и клавиатуры

## Объект Message

Когда пользователь пишет боту, aiogram создаёт объект `Message`. В нём хранится всё о сообщении:

```python
message.text             # текст сообщения
message.from_user.id     # Telegram ID пользователя (число)
message.from_user.first_name  # имя пользователя
message.from_user.username    # username (может быть None!)
message.chat.id          # ID чата
```

Методы объекта Message:
```python
await message.answer("текст")   # ответить в тот же чат
await message.reply("текст")    # ответить с цитированием
```

---

## Система фильтров

Декоратор `@dp.message(фильтр)` говорит диспетчеру: «запускай эту функцию, если сообщение проходит фильтр».

### Встроенные фильтры

```python
from aiogram.filters import CommandStart, Command
from aiogram import F

CommandStart()          # команда /start
Command("help")         # команда /help
Command("today", "t")   # /today или /t

F.text == "Привет"      # точно "Привет"
F.text.startswith("/")  # начинается с /
F.text                  # любое текстовое сообщение (не пустое)
F.photo                 # сообщение с фото
```

### Несколько условий

```python
# OR — одно или другое
@dp.message((F.text == "Да") | (F.text == "да"))
async def yes(message: Message): ...

# AND — оба условия
@dp.message(F.text, F.text.len() > 100)  # текст длиннее 100 символов
async def long_text(message: Message): ...
```

### Важное правило: порядок обработчиков

aiogram проверяет обработчики **сверху вниз**. Первый, чей фильтр сработал — обрабатывает сообщение, остальные игнорируются.

```python
# Так правильно: конкретное выше, общее ниже
@dp.message(F.text == "Привет")   # 1) проверяем конкретный текст
async def hello(m): ...

@dp.message(F.text)               # 2) всё остальное
async def catch_all(m): ...

# Так НЕПРАВИЛЬНО: catch_all поглотит всё и "Привет" никогда не дойдёт
@dp.message(F.text)               # ← слишком рано!
async def catch_all(m): ...

@dp.message(F.text == "Привет")   # ← никогда не вызовется
async def hello(m): ...
```

---

## Reply Keyboard

Reply Keyboard — это клавиатура из кнопок, которая появляется вместо системной клавиатуры телефона. Нажатие на кнопку отправляет её текст как обычное сообщение.

```python
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove

# Создание
keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="Кнопка 1"), KeyboardButton(text="Кнопка 2")],  # ряд 1
        [KeyboardButton(text="Кнопка 3")],                                    # ряд 2
    ],
    resize_keyboard=True,    # компактный размер (рекомендуется)
    one_time_keyboard=False, # если True — прячется после нажатия
)

# Отправить с клавиатурой
await message.answer("Привет!", reply_markup=keyboard)

# Убрать клавиатуру
await message.answer("Ок", reply_markup=ReplyKeyboardRemove())
```

### Структура keyboard — вложенный список

```python
keyboard=[
    [btn1, btn2],   # Первый ряд: две кнопки рядом
    [btn3],         # Второй ряд: одна кнопка на всю ширину
    [btn4, btn5, btn6],  # Третий ряд: три кнопки
]
```

---

## Inline Keyboard (для справки)

Есть ещё один тип кнопок — Inline. Они встраиваются прямо в сообщение (как кнопки у ботов-платёжных систем или опросов). Мы изучим их позже.

Отличие:
- **Reply Keyboard** — внизу экрана, нажатие = отправить текст
- **Inline Keyboard** — в сообщении, нажатие = callback (не виден в чате)

---

## Паттерн: константы для текста кнопок

Всегда храни текст кнопок в константах в начале файла:

```python
BTN_TODAY    = "📅 Сегодня"
BTN_TOMORROW = "📅 Завтра"
BTN_WEEK     = "📆 Неделя"
BTN_GROUP    = "👥 Группа"
```

Это позволяет использовать одно и то же значение и в создании кнопки, и в фильтре:

```python
KeyboardButton(text=BTN_TODAY)  # в клавиатуре
F.text == BTN_TODAY              # в обработчике
```

Если нужно изменить текст — меняешь только в одном месте.
