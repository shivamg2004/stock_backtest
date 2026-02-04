import pandas as pd
import numpy as np
from pathlib import Path

import sys
from pathlib import Path
# ensure local src is importable during tests
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'src'))
from strategy import generate_monthly_equal_weights
from backtest import run_backtest


def make_mock_prices(tickers=3, days=252*2):
    dates = pd.bdate_range(end=pd.Timestamp.today(), periods=days)
    np.random.seed(0)
    # simulate geometric Brownian motion
    returns = np.random.normal(loc=0.0005, scale=0.02, size=(len(dates), tickers))
    prices = 100 * (1 + pd.DataFrame(returns, index=dates, columns=[f'T{i}' for i in range(tickers)])).cumprod()
    return prices


def test_backtest_runs():
    prices = make_mock_prices()
    weights = generate_monthly_equal_weights(prices, lookback_months=3, top_n=2)
    cum, stats = run_backtest(prices, weights, cost=0.001)
    assert 'CAGR' in stats
    assert cum.iloc[-1] > 0
