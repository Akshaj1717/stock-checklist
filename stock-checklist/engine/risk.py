"""How bumpy a ticker is and how far it usually falls below its high."""
import numpy as np
import pandas as pd

from engine.data import clean_prices, last_n_years


def max_drawdown(curve):
    """Worst drop from a previous peak, e.g. -0.34 for -34%."""
    return (curve / curve.cummax() - 1).min()


def drawdown_series(close):
    """How far below its highest price so far, every day (0 = at a high, -0.2 = 20% below)."""
    close = clean_prices(close)
    return close / close.cummax() - 1


def annual_volatility(close, years=3):
    """Typical yearly up-or-down swing, from daily returns over the last `years`."""
    recent = last_n_years(clean_prices(close), years)
    return recent.pct_change().std() * np.sqrt(252)


def pullback_profile(close, years=10, normal_pct=90):
    """Summarize how far this ticker usually sits below its high."""
    dd = drawdown_series(last_n_years(clean_prices(close), years))
    return {
        "current": dd.iloc[-1],
        "typical": dd.median(),
        "normal_limit": np.percentile(dd, 100 - normal_pct),  # normal_pct% of days were shallower
        "worst": dd.min(),
        "series": dd,
    }
