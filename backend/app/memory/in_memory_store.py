from collections import defaultdict

from .store import MemoryItem, MemoryStore


class InMemoryStore(MemoryStore):
    def __init__(self) -> None:
        self._items: dict[str, list[MemoryItem]] = defaultdict(list)

    async def remember(self, item: MemoryItem) -> None:
        self._items[item.session_id].append(item)

    async def recall(self, session_id: str) -> list[MemoryItem]:
        return list(self._items.get(session_id, []))
