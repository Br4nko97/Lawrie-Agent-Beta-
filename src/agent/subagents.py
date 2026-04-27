from __future__ import annotations

from dataclasses import dataclass

from .llm import LLMClient


@dataclass
class SubAgent:
    name: str
    role: str

    def run(self, llm: LLMClient, task: str) -> str:
        system = f"You are sub-agent {self.name} specialized in {self.role}. Be concise and structured."
        return llm.complete(system, task)


class SubAgentManager:
    def __init__(self, max_subagents: int) -> None:
        self.max_subagents = min(10, max(1, max_subagents))
        self.pool: list[SubAgent] = []

    def ensure(self) -> None:
        if self.pool:
            return
        defaults = [
            ("MacroNews", "macro economics and geopolitics"),
            ("Quant", "statistical pattern detection"),
            ("Risk", "risk management and position sizing"),
        ]
        for name, role in defaults[: self.max_subagents]:
            self.pool.append(SubAgent(name=name, role=role))

    def delegate(self, llm: LLMClient, task: str) -> list[str]:
        self.ensure()
        return [a.run(llm, task) for a in self.pool]
