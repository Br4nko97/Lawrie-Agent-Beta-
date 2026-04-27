from __future__ import annotations

from pathlib import Path


class FileSystemTool:
    def search(self, root: str, pattern: str, limit: int = 30) -> list[str]:
        base = Path(root).expanduser()
        results: list[str] = []
        for path in base.rglob("*"):
            if len(results) >= limit:
                break
            if pattern.lower() in path.name.lower():
                results.append(str(path))
        return results
