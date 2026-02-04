Presentation — 2-minute walkthrough

1) Opening (20s)
- One-liner: "This is a resume-ready momentum backtest built in Python; it compares a 6-month momentum top-10 strategy with a simple mean-reversion baseline and includes a demo dashboard." 
- Show the GIF (`outputs/cumulative.gif`) as a hook.

2) Data & Setup (20s)
- Mention data source: S&P500 historical adjusted closes via `yfinance` (2015–present by default).
- Repo contains `src/ingest.py`, `data/prices.parquet`, notebooks, and a Streamlit demo.

3) Strategy summary (30s)
- Momentum: rank tickers by 6-month returns, equal-weight top-10, monthly rebalanced.
- Mean-reversion: rank by 20-day z-score of returns, buy largest losers, equal-weight top-10.
- Backtester handles turnover cost, outputs CAGR, Sharpe, max drawdown.

4) Results (30s)
- Show metrics: Momentum (CAGR≈28%, Sharpe≈1.16, MaxDD≈-39%), Mean-Reversion (CAGR≈16%, Sharpe≈0.68).
- Point to `outputs/strategy_stats.csv` and `outputs/comparison.png` for details.

5) Demo & Next steps (20s)
- Live demo: run `streamlit run src/app.py`, upload `data/prices.parquet`, adjust sliders, download results.
- Next: add position sizing, transaction-slippage models, or deploy the dashboard.

Notes:
- Files to show: `notebooks/data_ingest.ipynb`, `src/run_backtest.py`, `src/compare.py`, and `outputs/`.
- Resume bullet is in `outputs/resume_bullet.txt`.
