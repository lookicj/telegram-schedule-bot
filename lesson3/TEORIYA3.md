# Теория: Урок 3 — Базы данных и SQLite

## Что такое база данных

База данных — это организованное хранилище данных. Данные хранятся в **таблицах**, состоящих из **строк** и **столбцов**.

**SQLite** — это легковесная база данных, хранящаяся в одном файле (например `bot.db`). Она встроена в Python и не требует отдельного сервера. Идеальна для небольших проектов.

---

## Основы SQL

SQL — язык запросов к базам данных. Вот минимум, который нам нужен:

```sql
-- Создать таблицу (IF NOT EXISTS — не ошибиться если уже есть)
CREATE TABLE IF NOT EXISTS users (
    tg_id INTEGER PRIMARY KEY,  -- уникальный ключ строки
    group_name TEXT,            -- может быть NULL
    created_at TEXT NOT NULL
);

-- Добавить строку
INSERT INTO users(tg_id, group_name, created_at) VALUES(123, 'ИП-23', '2025-01-01');

-- Получить строку
SELECT group_name FROM users WHERE tg_id = 123;

-- Обновить строку
UPDATE users SET group_name = 'ЭК-22' WHERE tg_id = 123;

-- UPSERT: вставить или обновить если уже есть
INSERT INTO users(tg_id, group_name, created_at)
VALUES(123, 'ИП-23', '2025-01-01')
ON CONFLICT(tg_id) DO UPDATE SET group_name = 'ИП-23';
```

**Типы данных SQLite:**
- `INTEGER` — целое число
- `TEXT` — строка
- `REAL` — число с плавающей точкой
- `BLOB` — двоичные данные (редко)

---

## aiosqlite

`aiosqlite` — это асинхронная обёртка над стандартным `sqlite3`. Нужна потому что наш бот асинхронный.

Разница только в том, что перед вызовами ставим `await`:

```python
import aiosqlite

# Открыть соединение
conn = await aiosqlite.connect("bot.db")

# Выполнить запрос
await conn.execute("INSERT INTO users(tg_id) VALUES(?)", (123,))
await conn.commit()  # сохранить изменения!

# Получить результат
cur = await conn.execute("SELECT * FROM users WHERE tg_id=?", (123,))
row = await cur.fetchone()  # одна строка или None
rows = await cur.fetchall() # все строки

# Закрыть
await conn.close()
```

**Важно:** всегда вызывай `commit()` после изменений, иначе данные не сохранятся!

---

## row_factory

По умолчанию sqlite3 возвращает строки как **кортежи**:
```python
row = await cur.fetchone()
print(row[0])  # неудобно — нужно помнить порядок столбцов
```

С `row_factory = aiosqlite.Row` строки работают как **словари**:
```python
conn.row_factory = aiosqlite.Row
row = await cur.fetchone()
print(row["tg_id"])        # удобно!
print(dict(row))           # преобразовать в обычный dict
```

---

## Параметры в запросах

Никогда не подставляй переменные в SQL строкой — это опасно (SQL инъекции):

```python
# ❌ ОПАСНО
tg_id = 123
await conn.execute(f"SELECT * FROM users WHERE tg_id={tg_id}")

# ✅ ПРАВИЛЬНО — используй параметры через ?
await conn.execute("SELECT * FROM users WHERE tg_id=?", (tg_id,))
```

Заметь: второй аргумент — **кортеж**, даже если параметр один: `(tg_id,)` — запятая обязательна!

---

## Паттерн: класс DB

Хорошая практика — вынести всю работу с БД в отдельный класс:

```python
class DB:
    def __init__(self, path):
        self.path = path
        self.conn = None    # соединение открываем отдельно

    async def open(self):   # вызываем при старте бота
        self.conn = await aiosqlite.connect(self.path)

    async def close(self):  # вызываем при остановке
        if self.conn:
            await self.conn.close()

    async def get_user(self, tg_id):
        # логика получения пользователя
        ...
```

Это даёт нам:
- Чёткое разделение: бот работает с данными через методы, а не с SQL напрямую
- Легко изменить реализацию (например, сменить БД) не трогая бота
- Удобное тестирование
