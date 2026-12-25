"""What an investment returned in the past, and the range of what a plan could become."""
import numpy as np
import pandas as pd

from engine.data import clean_prices


def annualized_returns(close, periods=(1, 3, 5, 10)):
    """Average yearly return (CAGR) over the last N years. NaN if not enough history."""
    close = clean_prices(close)
    end_date, end_price = close.index[-1], close.iloc[-1]
    out = {}
    for years in periods:
        cutoff = end_date - pd.DateOffset(years=years)
        if close.index[0] > cutoff:              # ticker didn't exist yet
            out[f"{years}Y"] = None
            continue
        start_price = close.loc[cutoff:].iloc[0]  # first trading day on/after cutoff
        out[f"{years}Y"] = (end_price / start_price) ** (1 / years) - 1
    return pd.Series(out, dtype="float64")


def historical_outcomes(close, initial=2000, monthly=0, years=5):
    """Replay: for every past starting month, what the plan would have grown to.
    Returns a Series: index = start month, value = ending balance."""
    prices = clean_prices(close).resample("ME").last().dropna()
    n = years * 12

    end_price = prices.shift(-n)
    # sum of 1/price over the n months of contributions, aligned to the start month
    inv_sum = (1 / prices).rolling(n).sum().shift(-(n - 1))

    final = end_price * (initial / prices + monthly * inv_sum)
    return final.dropna()


def simulate_outcomes(close, initial=2000, monthly=0, years=5,
                      n_sims=5000, block=12, seed=42):
    """Block bootstrap: build n_sims possible futures by stitching together random
    `block`-month chunks of real past monthly returns. Returns ending balances."""
    prices = clean_prices(close).resample("ME").last().dropna()
    r = prices.pct_change().dropna().to_numpy()
    n = years * 12
    if len(r) < block * 2:
        return np.array([])  # not enough history to stitch together

    rng = np.random.default_rng(seed)
    n_blocks = -(-n // block)                                      # ceiling division
    starts = rng.integers(0, len(r) - block + 1, size=(n_sims, n_blocks))
    idx = (starts[:, :, None] + np.arange(block)).reshape(n_sims, -1)[:, :n]
    R = r[idx]                                                     # (n_sims, n) returns

    growth = np.cumprod(1 + R, axis=1)                             # value of $1 over time
    g_end = growth[:, -1]
    g_before = np.hstack([np.ones((n_sims, 1)), growth[:, :-1]])   # growth before each month
    # each deposit at month k grows by g_end / g_before[k]
    return g_end * (initial + monthly * (1 / g_before).sum(axis=1))
