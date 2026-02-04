from pathlib import Path
import sys
import pandas as pd

base = Path(__file__).resolve().parents[1]
data_path = base / 'data' / 'prices.parquet'

if not data_path.exists():
    raise SystemExit(f'prices.parquet not found at {data_path}. Run ingest first.')

prices = pd.read_parquet(data_path)

# ensure local src is importable
sys.path.insert(0, str(base / 'src'))
from strategy import generate_monthly_equal_weights
from backtest import run_backtest

weights = generate_monthly_equal_weights(prices, lookback_months=6, top_n=10)
cum, stats = run_backtest(prices, weights, cost=0.0005)

print('Backtest stats:')
for k, v in stats.items():
    print(f'{k}: {v:.6f}')

out = base / 'data' / 'cum_series.csv'
cum.to_frame('cum').to_csv(out)
print('Saved cumulative series to', out)
