from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field


class MemoryItem(BaseModel):
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    key: str
    value: str
    confidence: float = 0.5
    source: str = "unknown"


class Signal(BaseModel):
    pair: str
    side: Literal["BUY", "SELL"]
    entry: float
    take_profit: float
    stop_loss: float
    confidence: float
    reasoning: str
    timeframe: str = "H1"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class AgentDecision(BaseModel):
    answer: str
    confidence: float
    assumptions: list[str] = Field(default_factory=list)
    needs_confirmation: bool = False
