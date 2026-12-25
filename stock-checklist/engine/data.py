"""Loading and cleaning price data. The only module that talks to the internet."""
import pandas as pd


def clean_prices(close):
    """Drop blank prices and make sure dates are in order."""
    return close.dropna().sort_index()


def load_history(symbol, period="max"):
    """Daily closing prices (adjusted for dividends and splits) from Yahoo Finance."""
    import yfinance as yf  # imported here so tests never need the network
    return clean_prices(yf.Ticker(symbol).history(period=period)["Close"])


def last_n_years(close, years):
    """The most recent `years` of prices."""
    return close.loc[close.index[-1] - pd.DateOffset(years=years):]
