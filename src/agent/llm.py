from __future__ import annotations

from typing import Any

import httpx
from tenacity import retry, stop_after_attempt, wait_fixed

from .config import Settings


class LLMClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    @retry(stop=stop_after_attempt(3), wait=wait_fixed(1))
    def complete(self, system: str, user: str) -> str:
        provider = self.settings.llm_provider
        if provider == "ollama_cloud":
            return self._ollama_cloud(system, user)
        if provider == "custom":
            return self._custom(system, user)
        return (
            "[Fallback mode] Configure provider/API keys in .env for live LLM output. "
            f"Prompt snippet: {user[:300]}"
        )

    def _ollama_cloud(self, system: str, user: str) -> str:
        url = f"{self.settings.ollama_base_url.rstrip('/')}/chat"
        headers = {"Content-Type": "application/json"}
        if self.settings.ollama_api_key:
            headers["Authorization"] = f"Bearer {self.settings.ollama_api_key}"

        payload: dict[str, Any] = {
            "model": self.settings.llm_model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "stream": False,
            "options": {"temperature": self.settings.llm_temperature},
        }
        with httpx.Client(timeout=60) as client:
            resp = client.post(url, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
        return data.get("message", {}).get("content", "") or str(data)

    def _custom(self, system: str, user: str) -> str:
        if not self.settings.custom_llm_base_url:
            raise ValueError("CUSTOM_LLM_BASE_URL is required for custom provider")
        headers = {"Content-Type": "application/json"}
        if self.settings.custom_llm_api_key:
            headers["Authorization"] = f"Bearer {self.settings.custom_llm_api_key}"
        payload = {
            "model": self.settings.llm_model,
            "system": system,
            "prompt": user,
            "temperature": self.settings.llm_temperature,
            "max_tokens": self.settings.llm_max_tokens,
        }
        with httpx.Client(timeout=60) as client:
            resp = client.post(self.settings.custom_llm_base_url, headers=headers, json=payload)
            resp.raise_for_status()
            data = resp.json()
        return data.get("text") or data.get("output") or str(data)
