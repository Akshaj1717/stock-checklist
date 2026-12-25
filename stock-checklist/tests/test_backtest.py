import numpy as np
import pandas as pd
import pytest

from engine.backtest import compare_to_benchmark, run_200dma_backtest


def test_rising_market_rule_matches_buy_and_hold_after_warmup(steady):
    # A price that only goes up is always above its average, so the rule is always invested
    curves, stats = run_200dma_backtest(steady)
    assert stats.loc["200-day rule", "Days invested"] == pytest.approx(1.0, abs=0.01)
    assert curves["200-day rule"].iloc[-1] == pytest.approx(curves["Buy & hold"].iloc[-1], rel=0.01)


def test_backtest_starts_after_200_day_warmup(random_walk):
    curves, _ = run_200dma_backtest(random_walk)
    assert curves.index[0] == random_walk.index[199]
    assert curves.notna().all().all()


def test_no_look_ahead_rule_cannot_dodge_a_one_day_crash():
    # Flat for 300 days, then a 50% one-day crash. The rule can only react the NEXT day,
    # so it must take the full hit, exactly like buy & hold.
    idx = pd.bdate_range("2020-01-01", periods=301)
    close = pd.Series(np.linspace(100, 130, 301), index=idx)
    close.iloc[-1] = close.iloc[-2] * 0.5
    _, stats = run_200dma_backtest(close)
    assert stats.loc["200-day rule", "Final value"] == pytest.approx(stats.loc["Buy & hold", "Final value"])


def test_benchmark_comparison_uses_only_shared_dates(steady, random_walk):
    curves, stats = compare_to_benchmark(random_walk, steady.loc["2015":])
    assert curves.index[0] >= pd.Timestamp("2015-01-01", tz="America/New_York")
    assert curves.notna().all().all()
    assert set(stats.index) == {"This ticker", "Benchmark"}
