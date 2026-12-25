"""Shared fake price data. Every test uses prices where we know the right answer."""
import numpy as np
import pandas as pd
import pytest

TZ = "America/New_York"


def monthly_growth_prices(start="2005-01-01", end="2026-11-01", rate=0.01):
    """Daily prices that grow by exactly `rate` each calendar month."""
    idx = pd.date_range(start, end, freq="D", tz=TZ)
    months = (idx.year - idx[0].year) * 12 + (idx.month - idx[0].month)
    return pd.Series(100 * (1 + rate) ** months, index=idx)


@pytest.fixture
def steady():
    return monthly_growth_prices()


@pytest.fixture
def flat():
    idx = pd.date_range("2005-01-01", "2026-11-01", freq="D", tz=TZ)
    return pd.Series(50.0, index=idx)


@pytest.fixture
def random_walk():
    rng = np.random.default_rng(0)
    idx = pd.bdate_range("2010-01-01", "2026-11-20", tz=TZ)
    return pd.Series(100 * np.cumprod(1 + rng.normal(0.0004, 0.012, len(idx))), index=idx)
