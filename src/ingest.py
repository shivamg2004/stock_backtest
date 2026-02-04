import os
from pathlib import Path
import pandas as pd
import yfinance as yf
import requests


def get_sp500_tickers():
    url = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
    try:
        # try with requests to avoid 403 from some hosts
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
        r = requests.get(url, headers=headers, timeout=10)
        r.raise_for_status()
        tables = pd.read_html(r.text)
        df = tables[0]
        tickers = df['Symbol'].str.replace('.', '-', regex=False).tolist()
        return tickers
    except Exception:
        # fallback: small curated list if fetching fails
        fallback = [
            'AAPL','MSFT','AMZN','GOOGL','META','NVDA','TSLA','BRK-B','JPM','JNJ',
            'V','PG','MA','UNH','HD','BAC','XOM','CVX','PFE','MRK','ABBV','ADBE',
            'NFLX','INTC','CSCO','ORCL','CRM','CMCSA','PEP','KO','NKE','WMT'
        ]
        return fallback


def download_price_history(tickers, start='2015-01-01', end=None, interval='1d', threads=True):
    end = end or pd.Timestamp.today().strftime('%Y-%m-%d')
    data = yf.download(tickers, start=start, end=end, interval=interval, group_by='ticker', threads=threads, auto_adjust=True, progress=False)

    if isinstance(data.columns, pd.MultiIndex):
        prices = {}
        for t in tickers:
            if t in data.columns.levels[0]:
                try:
                    prices[t] = data[t]['Close'].rename(t)
                except Exception:
                    continue
        price_df = pd.concat(prices, axis=1)
    else:
        # single ticker
        price_df = data['Close'].to_frame()
    return price_df


def save_prices(df, path=None):
    if path is None:
        base = Path(__file__).resolve().parents[1]
        path = base / 'data' / 'prices.parquet'
    else:
        path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(path)


def main():
    base = Path(__file__).resolve().parents[1]
    tickers = get_sp500_tickers()[:100]
    print(f"Downloading {len(tickers)} tickers...")
    prices = download_price_history(tickers)
    print(f"Downloaded price matrix with shape: {prices.shape}")
    out = base / 'data' / 'prices.parquet'
    save_prices(prices, out)
    print(f"Saved to {out}")


if __name__ == "__main__":
    main()
