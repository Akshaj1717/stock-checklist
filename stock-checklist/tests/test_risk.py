import numpy as np
import pandas as pd
import pytest

from engine.risk import annual_volatility, drawdown_series, max_drawdown, pullback_profile


def test_drawdowns_match_hand_calculation():
    idx = pd.bdate_range("2020-01-01", periods=8)
    p = pd.Series([100, 110, 99, 88, 110, 121, 60.5, 121], index=idx)
    assert drawdown_series(p).round(3).tolist() == [0, 0, -0.1, -0.2, 0, 0, -0.5, 0]
    assert max_drawdown(p) == pytest.approx(-0.5)


def test_volatility_of_alternating_one_percent_moves():
    idx = pd.bdate_range("2020-01-01", "2026-11-20")
    r = np.where(np.arange(len(idx)) % 2 == 0, 0.01, -0.01)
    close = pd.Series(100 * np.cumprod(1 + r), index=idx)
    assert annual_volatility(close) == pytest.approx(0.01 * np.sqrt(252), rel=0.01)


def test_pullback_profile_is_ordered_and_limit_splits_days(random_walk):
    prof = pullback_profile(random_walk)
    assert prof["worst"] <= prof["normal_limit"] <= prof["typical"] <= 0
    deeper = (prof["series"] < prof["normal_limit"]).mean()
    assert deeper == pytest.approx(0.10, abs=0.01)


def test_stock_at_its_high_has_zero_current_drawdown(steady):
    assert pullback_profile(steady)["current"] == 0
