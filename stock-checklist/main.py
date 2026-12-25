"""Run the checklist from the terminal: python main.py"""
import yfinance as yf
from checks import TESTS

symbols = ["VOO", "QQQ", "AAPL"]
icons = {"pass": "✅", "fail": "❌", "n/a": "➖"}

for s in symbols:
    ticker = yf.Ticker(s)
    info = ticker.info
    hist = ticker.history(period="1y")

    print(f"\n{s}")
    for name, test in TESTS.items():
        status, detail = test(info, hist)
        print(f"  {icons[status]} {name}: {detail}")
