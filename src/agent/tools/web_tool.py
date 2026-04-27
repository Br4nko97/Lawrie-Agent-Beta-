from __future__ import annotations

import httpx


class WebTool:
    def fetch(self, url: str) -> str:
        with httpx.Client(timeout=20) as client:
            resp = client.get(url)
            resp.raise_for_status()
            return resp.text[:20000]
