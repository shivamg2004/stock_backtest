import pandas as pd
import numpy as np


def compute_daily_returns(prices: pd.DataFrame) -> pd.DataFrame:
    return prices.pct_change().fillna(0)


def lookback_days(months: int) -> int:
    return int(round(months * 21))


def compute_momentum(prices: pd.DataFrame, lookback_months: int = 6) -> pd.Series:
    days = lookback_days(lookback_months)
    return prices.pct_change(periods=days)


def generate_monthly_equal_weights(prices: pd.DataFrame, lookback_months: int = 6, top_n: int = 10) -> pd.DataFrame:
    prices = prices.copy().dropna(axis=1, how='all')
    rebal_dates = prices.resample('ME').last().index
    days = lookback_days(lookback_months)

    weights = []
    for date in rebal_dates:
        if date not in prices.index:
            # pick nearest prior date
            date = prices.index.asof(date)
        past_idx = prices.index.get_indexer([date])[0]
        if past_idx - days < 0:
            # not enough history
            weights.append(pd.Series(0, index=prices.columns))
            continue
        start_idx = past_idx - days
        start_date = prices.index[start_idx]
        past_return = prices.loc[date] / prices.loc[start_date] - 1
        past_return = past_return.replace([np.inf, -np.inf], np.nan)
        top = past_return.nlargest(top_n).dropna()
        w = pd.Series(0.0, index=prices.columns)
        if len(top) > 0:
            w[top.index] = 1.0 / len(top)
        weights.append(w)

    weight_df = pd.DataFrame(weights, index=rebal_dates).sort_index()
    weight_df = weight_df.reindex(prices.index, method='ffill').fillna(0)
    return weight_df


def generate_monthly_mean_reversion_weights(prices: pd.DataFrame, lookback_days: int = 20, top_n: int = 10) -> pd.DataFrame:
    """Mean-reversion: compute lookback returns, z-score across tickers, buy the most negative z-scores (biggest losers)."""
    prices = prices.copy().dropna(axis=1, how='all')
    rebal_dates = prices.resample('ME').last().index

    weights = []
    for date in rebal_dates:
        if date not in prices.index:
            date = prices.index.asof(date)
        past_idx = prices.index.get_indexer([date])[0]
        start_idx = max(0, past_idx - lookback_days)
        start_date = prices.index[start_idx]
        lookback_ret = prices.loc[date] / prices.loc[start_date] - 1
        # compute zscore across tickers
        mean = lookback_ret.mean()
        std = lookback_ret.std()
        if std == 0 or pd.isna(std):
            z = (lookback_ret - mean) * 0
        else:
            z = (lookback_ret - mean) / std
        # pick most negative z (losers)
        picks = z.nsmallest(top_n).dropna()
        w = pd.Series(0.0, index=prices.columns)
        if len(picks) > 0:
            w[picks.index] = 1.0 / len(picks)
        weights.append(w)

    weight_df = pd.DataFrame(weights, index=rebal_dates).sort_index()
    weight_df = weight_df.reindex(prices.index, method='ffill').fillna(0)
    return weight_df
