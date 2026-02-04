from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import imageio
import numpy as np

base = Path(__file__).resolve().parents[1]
data_path = base / 'data' / 'prices.parquet'
cum_path = base / 'data' / 'cum_series.csv'
out_dir = base / 'outputs'
out_dir.mkdir(exist_ok=True)

if not data_path.exists() or not cum_path.exists():
    raise SystemExit('Run ingest and run_backtest first to produce data and cum_series.csv')

prices = pd.read_parquet(data_path)
cum = pd.read_csv(cum_path, index_col=0, parse_dates=True).squeeze()

from strategy import generate_monthly_equal_weights
from backtest import run_backtest

weights = generate_monthly_equal_weights(prices, lookback_months=6, top_n=10)
cum2, stats = run_backtest(prices, weights, cost=0.0005)

# 1) Plot cumulative series
plt.figure(figsize=(10,5))
plt.plot(cum2.index, cum2.values, label='Strategy')
plt.title('Cumulative Portfolio Value')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig(out_dir / 'cumulative.png')
plt.close()

# 2) Trade table (rebalance snapshots)
rebal = weights.loc[weights.sum(axis=1) > 0]
rows = []
for d, row in rebal.iterrows():
    picks = row[row > 0]
    for t, w in picks.items():
        rows.append({'date': d, 'ticker': t, 'weight': float(w)})
trade_df = pd.DataFrame(rows).sort_values(['date','ticker'])
trade_df.to_csv(out_dir / 'trade_table.csv', index=False)

# 3) GIF of cumulative growth (sampled to limit frames)
frames = []
tmp = out_dir / 'frames'
tmp.mkdir(exist_ok=True)
dates = cum2.index
max_frames = 200
if len(dates) <= max_frames:
    idxs = list(range(1, len(dates)+1))
else:
    idxs = (np.linspace(1, len(dates), max_frames)).astype(int).tolist()

for count, i in enumerate(idxs, 1):
    fig, ax = plt.subplots(figsize=(8,4))
    ax.plot(dates[:i], cum2.values[:i], color='C0')
    ax.set_xlim(dates[0], dates[-1])
    ax.set_ylim(cum2.min()*0.98, cum2.max()*1.02)
    ax.set_title(f'Cumulative Portfolio Value — {dates[i-1].date()}')
    ax.grid(True)
    fpath = tmp / f'frame_{count:04d}.png'
    fig.tight_layout()
    fig.savefig(fpath)
    plt.close(fig)
    frames.append(imageio.v2.imread(str(fpath)))

gif_path = out_dir / 'cumulative.gif'
imageio.mimsave(gif_path, frames, fps=15)

# 4) Resume bullet
bullet = f"Developed a Python momentum backtest (top-10 monthly rebalanced) — CAGR={stats['CAGR']:.2%}, Sharpe={stats['Sharpe']:.2f}, MaxDD={stats['Max Drawdown']:.1%}."
(out_dir / 'resume_bullet.txt').write_text(bullet)

print('Report generated in', out_dir)
