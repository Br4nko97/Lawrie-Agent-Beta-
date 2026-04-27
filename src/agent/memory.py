from __future__ import annotations

import json
from pathlib import Path

from .models import MemoryItem


class EvolvingMemory:
    def __init__(self, path: str) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self.path.write_text("[]", encoding="utf-8")

    def _read(self) -> list[MemoryItem]:
        payload = json.loads(self.path.read_text(encoding="utf-8"))
        return [MemoryItem(**x) for x in payload]

    def _write(self, items: list[MemoryItem]) -> None:
        self.path.write_text(
            json.dumps([m.model_dump(mode="json") for m in items], indent=2),
            encoding="utf-8",
        )

    def add(self, memory: MemoryItem) -> None:
        items = self._read()
        items.append(memory)
        self._write(items[-5000:])

    def search(self, keyword: str, limit: int = 20) -> list[MemoryItem]:
        keyword = keyword.lower().strip()
        if not keyword:
            return []
        found = [m for m in self._read() if keyword in f"{m.key} {m.value}".lower()]
        return found[-limit:]

    def reinforce(self, key: str, delta: float = 0.1) -> None:
        items = self._read()
        for idx in range(len(items) - 1, -1, -1):
            if items[idx].key == key:
                items[idx].confidence = min(1.0, max(0.0, items[idx].confidence + delta))
                break
        self._write(items)
