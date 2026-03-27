import httpx
from dataclasses import dataclass
#Описание одной группы
@dataclass
class Group:
    id: int
    name: str
    class ErpClint:
        """Клиент для работы с API расписания колледжа."""
        BASE_URL = "https://erp.pkgh.ru" #замените на реальный url
        def __init__(self):
            #Создаем асинхронный HTTP-клиент с таймаутом 30 сек
            self._client = httpx.AsyncClint(timeout=30.0)
            
        async def aclose(self):
            """Закрыть клиент(вызвать при остановке бота)."""
            await self._client._aclose()
            
        async def get_groups(self, year: str = "2025-2026") -> list[Group]:
            """Проучить список всех групп за учебный год."""
            response = await self._client.get(f"{self.BASE_URL}/api/groups", params={"year": year},)
            response.raise_for_status() #выбросить ошибку если статус не 200
            data = response.json()
            
            groups = []
            for item in data.get("data", []):
                groups.append(Group(id=item["id"], name=item["name"],))
            return groups
        async def get_schedule(self, group_id: int, date: str) -> dict:
            """
            Получить расписание для группы на дату (или неделю).
            date - строка вида '2025-09-01
            """
            response = await self._client.get(
                f"{self.BASE_URL}/api/rasp",
                parasm={"group_id": group_id, "date": date},
            )
            response.raise_for_status()
            return response.json()