"""Strategy backtests and benchmark comparisons."""
import pandas as pd

from engine.data import clean_prices
from engine.risk import max_drawdown


def _summary(curves, starting):
    return pd.DataFrame({
        "Final value": curves.iloc[-1],
        "Total return": curves.iloc[-1] / starting - 1,
        "Max drawdown": curves.apply(max_drawdown),
    })


def run_200dma_backtest(close, starting=10_000):
    """Buy & hold vs. only holding while above the 200-day average.
    Returns (curves, stats)."""
    close = clean_prices(close)
    daily_return = close.pct_change().fillna(0)

    ma_200 = close.rolling(200).mean()
    position = (close > ma_200).shift(1, fill_value=False)  # act the day after the signal

    start = ma_200.first_valid_index()                       # skip the warm-up period
    daily_return = daily_return.loc[start:].copy()
    daily_return.iloc[0] = 0                                 # day one is the starting point for both
    position = position.loc[start:]
    strategy_return = daily_return.where(position, 0)

    curves = pd.DataFrame({
        "Buy & hold": (1 + daily_return).cumprod() * starting,
        "200-day rule": (1 + strategy_return).cumprod() * starting,
    })
    stats = _summary(curves, starting)
    stats.loc["Buy & hold", "Days invested"] = 1.0
    stats.loc["200-day rule", "Days invested"] = position.mean()
    return curves, stats


def compare_to_benchmark(close, bench_close, starting=10_000):
    """Buy & hold this ticker vs. buy & hold the benchmark, over shared dates."""
    prices = pd.concat({"This ticker": clean_prices(close),
                        "Benchmark": clean_prices(bench_close)}, axis=1, sort=True).dropna()
    curves = (1 + prices.pct_change().fillna(0)).cumprod() * starting
    return curves, _summary(curves, starting)
