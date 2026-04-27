# Lawrie Forex Agent (Python + Telegram)

Agent locale in Python con:
- memoria evolutiva persistente (`data/memory.json`);
- ragionamento con stima di confidenza (quando essere cauto vs assertivo);
- delega task a sub-agents (fino a `MAX_SUBAGENTS`, max hard cap 10);
- strumenti base per web/file system/matematica;
- specializzazione forex per generare signal (entry / TP / SL) da serie prezzi;
- integrazione Telegram BotFather.

## ⚠️ Risk disclaimer
Questo software **non è consulenza finanziaria**. I signal sono sperimentali e vanno sempre validati manualmente.

## Setup rapido

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
cp .env.example .env
```

Compila `.env` con:
- `TELEGRAM_BOT_TOKEN`
- provider/model LLM (`LLM_PROVIDER`, `LLM_MODEL`), default `ollama_cloud` + `minimax-m2.7:cloud`
- API keys/tokens necessari

## Avvio

```bash
python -m agent.telegram_bot
```

## Uso in Telegram
- `/start`
- messaggi liberi: analisi/ragionamento forex
- signal da prezzi:
  - `/signal EURUSD 1.0821,1.0825,1.0830,...` (minimo 30 valori)

## Architettura
- `agent/config.py`: lettura centralizzata `.env`
- `agent/llm.py`: provider abstraction (ollama cloud + custom endpoint)
- `agent/memory.py`: memoria persistente + reinforcement
- `agent/subagents.py`: orchestration sub-agents
- `agent/core.py`: reasoning principale + salvataggio signals
- `agent/forex/analyzer.py`: heuristics momentum/volatilità per signal
- `agent/telegram_bot.py`: interfaccia chat Telegram

## Migliorie consigliate (prossimo step)
1. Connettore broker reale (paper trading prima di live).
2. Ingestion news live (calendar macro + sentiment) con cache e scoring.
3. Backtesting e walk-forward analysis.
4. Risk engine avanzato (position sizing, correlation caps, drawdown kill-switch).
5. Multi-timeframe charting con indicatori robusti e feature engineering.
