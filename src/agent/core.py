from __future__ import annotations

import json
from pathlib import Path

from .config import Settings
from .forex.analyzer import ForexAnalyzer
from .llm import LLMClient
from .memory import EvolvingMemory
from .models import AgentDecision, MemoryItem, Signal
from .subagents import SubAgentManager


class LawrieForexAgent:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.llm = LLMClient(settings)
        self.memory = EvolvingMemory(settings.memory_db_path)
        self.forex = ForexAnalyzer()
        self.subagents = SubAgentManager(settings.max_subagents)
        self.signals_path = Path(settings.signals_db_path)
        self.signals_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.signals_path.exists():
            self.signals_path.write_text("[]", encoding="utf-8")

    def reason(self, user_msg: str) -> AgentDecision:
        memory_hits = self.memory.search(user_msg, limit=5)
        context = "\n".join(f"- {m.key}: {m.value} (c={m.confidence:.2f})" for m in memory_hits)
        delegated = self.subagents.delegate(self.llm, f"Analyze for forex decisioning: {user_msg}")

        system = (
            "You are an elite forex reasoning engine. State assumptions explicitly, separate facts vs hypotheses, "
            "and provide a confidence score [0,1]."
        )
        prompt = (
            f"User request:\n{user_msg}\n\n"
            f"Relevant memory:\n{context or '- none'}\n\n"
            f"Sub-agent findings:\n" + "\n\n".join(delegated)
        )
        raw = self.llm.complete(system, prompt)

        confidence = 0.55
        if "confidence:" in raw.lower():
            try:
                snippet = raw.lower().split("confidence:", 1)[1].split()[0].replace(",", ".")
                confidence = max(0.0, min(1.0, float(snippet)))
            except Exception:
                confidence = 0.55

        needs_confirmation = confidence < 0.65 or "unknown" in raw.lower()
        decision = AgentDecision(
            answer=raw,
            confidence=confidence,
            assumptions=["Market regime may shift quickly", "News latency risk"],
            needs_confirmation=needs_confirmation,
        )
        self.memory.add(MemoryItem(key="chat", value=user_msg, confidence=0.6, source="telegram"))
        self.memory.add(MemoryItem(key="reasoning", value=decision.answer[:1000], confidence=confidence, source="llm"))
        return decision

    def generate_signal_from_prices(self, pair: str, prices: list[float]) -> Signal | None:
        signal = self.forex.generate_signal(pair, prices)
        if not signal:
            return None
        history = json.loads(self.signals_path.read_text(encoding="utf-8"))
        history.append(signal.model_dump(mode="json"))
        self.signals_path.write_text(json.dumps(history[-1000:], indent=2), encoding="utf-8")
        return signal
