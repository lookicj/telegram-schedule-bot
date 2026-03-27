import aiosqlite
from datetime import datetime, timezone

def utcnow() -> str:
    """Возвращает текущее время utc в виде строки"""
    return datetime.now(timezone.utc).isoformat()

#SQL для создания таблиц(Выполняеться)
SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    tg_id INTEGER PRIMART KEY,
    group_name TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
"""
class DB:
    """Класс для работы с базой данных."""
    
    def __init__(self,path: str):
        self.path = path
        self.conn = None #Соединение откроем позже
    async def open(self):
        """Открыть соединение и создать таблицы если их нет"""
        self.conn = await aiosqlite.connect(self.path)
        self.conn.row_factory = aiosqlite.Row #Строки как dict
        await self.conn.executescript(SCHEMA)
        await self.conn.commit()
        print(f"База данных открыта: {self.path}")
    async def close(self):
        """Закрыть сообщение."""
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
           "select group_name from users where tg_id=?", (tg_id), 
        )
        row = await cur.fetchone()
        if row:
            return row["group_name"]
        return None