from __future__ import annotations

from statistics import mean

from agent.models import Signal


class ForexAnalyzer:
    """Heuristic analyzer: combines simple momentum + volatility into draft signals."""

    def generate_signal(self, pair: str, prices: list[float]) -> Signal | None:
        if len(prices) < 30:
            return None

        short = mean(prices[-10:])
        long = mean(prices[-30:])
        current = prices[-1]
        vol = max(0.0001, mean(abs(prices[i] - prices[i - 1]) for i in range(1, len(prices))))

        side = "BUY" if short > long else "SELL"
        rr = 2.0
        sl_distance = vol * 2
        tp_distance = sl_distance * rr

        if side == "BUY":
            stop_loss = current - sl_distance
            take_profit = current + tp_distance
        else:
            stop_loss = current + sl_distance
            take_profit = current - tp_distance

        confidence = min(0.95, 0.50 + abs(short - long) / max(vol, 1e-8))
        return Signal(
            pair=pair,
            side=side,
            entry=round(current, 6),
            take_profit=round(take_profit, 6),
            stop_loss=round(stop_loss, 6),
            confidence=round(float(confidence), 3),
            reasoning=(
                f"Momentum {'bullish' if side == 'BUY' else 'bearish'}: MA10={short:.6f}, MA30={long:.6f}, "
                f"vol={vol:.6f}, RR=1:{rr:.1f}."
            ),
        )
