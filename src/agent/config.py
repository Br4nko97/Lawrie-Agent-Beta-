from __future__ import annotations

from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    telegram_bot_token: str = Field(alias="TELEGRAM_BOT_TOKEN")
    telegram_allowed_chat_ids: str = Field(default="", alias="TELEGRAM_ALLOWED_CHAT_IDS")

    llm_provider: Literal["openai", "anthropic", "groq", "ollama_cloud", "custom"] = Field(
        default="ollama_cloud", alias="LLM_PROVIDER"
    )
    llm_model: str = Field(default="minimax-m2.7:cloud", alias="LLM_MODEL")
    llm_temperature: float = Field(default=0.2, alias="LLM_TEMPERATURE")
    llm_max_tokens: int = Field(default=1200, alias="LLM_MAX_TOKENS")

    openai_api_key: str | None = Field(default=None, alias="OPENAI_API_KEY")
    anthropic_api_key: str | None = Field(default=None, alias="ANTHROPIC_API_KEY")
    groq_api_key: str | None = Field(default=None, alias="GROQ_API_KEY")
    minimax_api_key: str | None = Field(default=None, alias="MINIMAX_API_KEY")
    custom_llm_base_url: str | None = Field(default=None, alias="CUSTOM_LLM_BASE_URL")
    custom_llm_api_key: str | None = Field(default=None, alias="CUSTOM_LLM_API_KEY")

    ollama_base_url: str = Field(default="https://ollama.com/api", alias="OLLAMA_BASE_URL")
    ollama_api_key: str | None = Field(default=None, alias="OLLAMA_API_KEY")

    agent_name: str = Field(default="LawrieFX", alias="AGENT_NAME")
    max_subagents: int = Field(default=10, alias="MAX_SUBAGENTS")
    memory_db_path: str = Field(default="data/memory.json", alias="MEMORY_DB_PATH")
    signals_db_path: str = Field(default="data/signals.json", alias="SIGNALS_DB_PATH")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    forex_news_feed_url: str | None = Field(default=None, alias="FOREX_NEWS_FEED_URL")
    forex_default_pairs: str = Field(default="EURUSD,GBPUSD,USDJPY,XAUUSD", alias="FOREX_DEFAULT_PAIRS")
    broker_name: str | None = Field(default=None, alias="BROKER_NAME")
    broker_api_key: str | None = Field(default=None, alias="BROKER_API_KEY")
    broker_api_secret: str | None = Field(default=None, alias="BROKER_API_SECRET")
    risk_per_trade: float = Field(default=0.01, alias="RISK_PER_TRADE")
    max_open_trades: int = Field(default=5, alias="MAX_OPEN_TRADES")

    @property
    def allowed_chat_ids(self) -> set[int]:
        if not self.telegram_allowed_chat_ids.strip():
            return set()
        return {int(x.strip()) for x in self.telegram_allowed_chat_ids.split(",") if x.strip()}

    @property
    def default_pairs(self) -> list[str]:
        return [x.strip().upper() for x in self.forex_default_pairs.split(",") if x.strip()]
