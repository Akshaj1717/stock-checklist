import numpy as np
import pandas as pd
import pytest

from engine.returns import annualized_returns, historical_outcomes, simulate_outcomes
from tests.conftest import monthly_growth_prices


# ---------- annualized_returns ----------

def test_cagr_of_price_doubling_every_year_is_100_percent():
    idx = pd.date_range("2010-01-01", "2026-11-06", freq="D", tz="America/New_York")
    close = pd.Series(100 * 2 ** ((idx - idx[0]).days / 365.25), index=idx)
    out = annualized_returns(close)
    assert out.round(2).tolist() == [1.0, 1.0, 1.0, 1.0]


def test_cagr_is_nan_when_history_is_too_short():
    out = annualized_returns(monthly_growth_prices(start="2023-01-01"))
    assert out[["1Y", "3Y"]].notna().all()
    assert out[["5Y", "10Y"]].isna().all()


def test_cagr_ignores_a_blank_last_price(steady):
    with_blank = pd.concat([steady, pd.Series([np.nan], index=[steady.index[-1] + pd.Timedelta(days=1)])])
    pd.testing.assert_series_equal(annualized_returns(with_blank), annualized_returns(steady))


# ---------- historical_outcomes (replay) ----------

def test_replay_lump_sum_matches_compound_growth(steady):
    out = historical_outcomes(steady, initial=1000, monthly=0, years=5)
    assert out.iloc[0] == pytest.approx(1000 * 1.01 ** 60)


def test_replay_flat_price_returns_exactly_what_was_put_in(flat):
    out = historical_outcomes(flat, initial=2000, monthly=100, years=3)
    assert np.allclose(out, 2000 + 100 * 36)


def test_replay_matches_month_by_month_loop(random_walk):
    out = historical_outcomes(random_walk, initial=1000, monthly=100, years=5)
    p = random_walk.resample("ME").last()
    shares = 1000 / p.iloc[0] + sum(100 / p.iloc[k] for k in range(60))
    assert out.iloc[0] == pytest.approx(shares * p.iloc[60])


# ---------- simulate_outcomes (block bootstrap) ----------

def test_simulation_of_steady_growth_has_one_exact_answer(steady):
    out = simulate_outcomes(steady, initial=1000, monthly=100, years=5)
    exact = 1000 * 1.01 ** 60 + sum(100 * 1.01 ** (60 - k) for k in range(60))
    assert out.min() == pytest.approx(exact)
    assert out.max() == pytest.approx(exact)


def test_simulation_is_repeatable_with_same_seed(random_walk):
    a = simulate_outcomes(random_walk, years=10)
    b = simulate_outcomes(random_walk, years=10)
    assert np.array_equal(a, b)


def test_simulation_agrees_with_replay_math_on_same_returns(steady):
    sim = simulate_outcomes(steady, initial=2000, monthly=50, years=4, n_sims=10)
    replay = historical_outcomes(steady, initial=2000, monthly=50, years=4)
    assert sim[0] == pytest.approx(replay.iloc[0])


def test_simulation_returns_empty_without_enough_history():
    out = simulate_outcomes(monthly_growth_prices(start="2026-01-01"), years=1)
    assert len(out) == 0
