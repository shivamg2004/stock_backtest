import pandas as pd
import numpy as np
from typing import Tuple, Dict


def run_backtest(prices: pd.DataFrame, weights: pd.DataFrame, cost: float = 0.0005) -> Tuple[pd.Series, Dict]:
    prices = prices.copy().sort_index()
    weights = weights.reindex(prices.index).ffill().fillna(0)

    daily_ret = prices.pct_change().fillna(0)

    # shift weights so trades executed at open of next day
    w_shift = weights.shift().fillna(0)

    port_ret = (w_shift * daily_ret).sum(axis=1)

    # transaction costs: apply on rebalance days where weights change
    turnover = weights.diff().abs().sum(axis=1)
    trade_cost = turnover * cost
    port_ret = port_ret - trade_cost

    cum = (1 + port_ret).cumprod()

    days = (cum.index[-1] - cum.index[0]).days / 365.25
    total_return = cum.iloc[-1] - 1
    cagr = (1 + total_return) ** (1 / days) - 1 if days > 0 else np.nan

    ann_vol = port_ret.std() * np.sqrt(252)
    ann_ret = port_ret.mean() * 252
    sharpe = ann_ret / ann_vol if ann_vol != 0 else np.nan

    rolling_max = cum.cummax()
    drawdown = cum / rolling_max - 1
    max_dd = drawdown.min()

    stats = {
        'CAGR': float(cagr),
        'Total Return': float(total_return),
        'Annual Vol': float(ann_vol),
        'Annual Return': float(ann_ret),
        'Sharpe': float(sharpe),
        'Max Drawdown': float(max_dd)
    }

    return cum, stats


if __name__ == '__main__':
    print('Run run_backtest() from scripts or notebooks')
