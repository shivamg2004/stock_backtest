from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

base = Path(__file__).resolve().parents[1]
data_path = base / 'data' / 'prices.parquet'
out_dir = base / 'outputs'
out_dir.mkdir(exist_ok=True)

if not data_path.exists():
    raise SystemExit('Run ingest first to create prices.parquet')

prices = pd.read_parquet(data_path)

import sys
sys.path.insert(0, str(base / 'src'))
from strategy import generate_monthly_equal_weights, generate_monthly_mean_reversion_weights
from backtest import run_backtest

# momentum
mom_w = generate_monthly_equal_weights(prices, lookback_months=6, top_n=10)
mom_cum, mom_stats = run_backtest(prices, mom_w)

# mean reversion
mrv_w = generate_monthly_mean_reversion_weights(prices, lookback_days=20, top_n=10)
mrv_cum, mrv_stats = run_backtest(prices, mrv_w)

# save stats
stats_df = pd.DataFrame({'momentum': mom_stats, 'mean_reversion': mrv_stats})
stats_df.to_csv(out_dir / 'strategy_stats.csv')

# plot comparison
plt.figure(figsize=(10,5))
plt.plot(mom_cum.index, mom_cum.values, label='Momentum')
plt.plot(mrv_cum.index, mrv_cum.values, label='Mean-Reversion')
plt.legend()
plt.title('Strategy comparison: Cumulative Value')
plt.grid(True)
plt.tight_layout()
plt.savefig(out_dir / 'comparison.png')

print('Momentum stats:')
for k, v in mom_stats.items():
    print(f'{k}: {v:.6f}')

print('\nMean-reversion stats:')
for k, v in mrv_stats.items():
    print(f'{k}: {v:.6f}')

print('\nOutputs written to', out_dir)
