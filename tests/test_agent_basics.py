from agent.forex import ForexAnalyzer
from agent.subagents import SubAgentManager


def test_subagent_cap() -> None:
    manager = SubAgentManager(max_subagents=50)
    assert manager.max_subagents == 10


def test_signal_generation() -> None:
    analyzer = ForexAnalyzer()
    prices = [1.0 + i * 0.0001 for i in range(40)]
    signal = analyzer.generate_signal("EURUSD", prices)
    assert signal is not None
    assert signal.pair == "EURUSD"
    assert signal.side in {"BUY", "SELL"}
