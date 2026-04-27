from __future__ import annotations

import logging
import re

from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters

from .config import Settings
from .core import LawrieForexAgent

PRICE_RE = re.compile(r"^/signal\s+([A-Za-z]{6,7})\s+(.+)$")


class TelegramInterface:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.agent = LawrieForexAgent(settings)

    def _is_allowed(self, chat_id: int) -> bool:
        allowed = self.settings.allowed_chat_ids
        return not allowed or chat_id in allowed

    async def start(self, update: Update, _: ContextTypes.DEFAULT_TYPE) -> None:
        if not update.effective_chat:
            return
        if not self._is_allowed(update.effective_chat.id):
            return
        await update.message.reply_text(
            "LawrieFX online. Comandi:\n"
            "/signal EURUSD 1.0821,1.0830,1.0842,...\n"
            "Oppure scrivi una richiesta di analisi forex."
        )

    async def on_message(self, update: Update, _: ContextTypes.DEFAULT_TYPE) -> None:
        if not update.effective_chat or not update.message or not update.message.text:
            return
        if not self._is_allowed(update.effective_chat.id):
            return

        text = update.message.text.strip()
        match = PRICE_RE.match(text)
        if match:
            pair = match.group(1).upper()
            prices = [float(x.strip()) for x in match.group(2).split(",") if x.strip()]
            signal = self.agent.generate_signal_from_prices(pair, prices)
            if not signal:
                await update.message.reply_text("Dati insufficienti (minimo 30 prezzi).")
                return
            await update.message.reply_text(
                (
                    f"SIGNAL {signal.pair} {signal.side}\n"
                    f"Entry: {signal.entry}\nTP: {signal.take_profit}\nSL: {signal.stop_loss}\n"
                    f"Confidence: {signal.confidence}\nReasoning: {signal.reasoning}"
                )
            )
            return

        decision = self.agent.reason(text)
        suffix = (
            "\n\n⚠️ Bassa certezza: conferma manuale consigliata."
            if decision.needs_confirmation
            else "\n\n✅ Certezza buona, ma verifica sempre execution/risk."
        )
        await update.message.reply_text(
            f"{decision.answer}\n\nConfidence: {decision.confidence:.2f}{suffix}"
        )


def run() -> None:
    settings = Settings()
    logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO))

    app = Application.builder().token(settings.telegram_bot_token).build()
    ui = TelegramInterface(settings)
    app.add_handler(CommandHandler("start", ui.start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, ui.on_message))
    app.run_polling()


if __name__ == "__main__":
    run()
