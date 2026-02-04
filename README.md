# Stock Backtest Project

Resume-ready stock market analysis and strategy backtest.

Quick start

1. Create a virtual environment and install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

2. Download price data (top 100 S&P500 tickers by default):

```powershell
python src\ingest.py
```

3. Open the notebook: `notebooks/data_ingest.ipynb` to explore data and begin backtesting.

What you'll find

- `src/ingest.py`: script to fetch S&P500 tickers and historical prices using `yfinance` and save to `data/prices.parquet`.
- `notebooks/data_ingest.ipynb`: starter notebook for EDA and simple strategy prototyping.

Next steps

- Implement a momentum strategy and a mean-reversion baseline.
- Build a simple backtester and evaluate metrics (CAGR, Sharpe, max drawdown).
- Add a Streamlit demo and a short resume bullet with results.
 
Demo and publishing

- Outputs (plots, trade table, GIF, resume bullet) are saved to `outputs/` after running `generate_report.py`.
- To prepare the repository for GitHub:

```powershell
cd "c:\Users\HP\Desktop\New folder\stock_backtest"
git init
git add .
git commit -m "Initial stock backtest project"
git branch -M main
git remote add origin <your-git-remote-url>
git push -u origin main
```

Run tests and CI

- A simple pytest suite is included under `tests/`. To run locally (in the venv):

```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements-lock.txt
pip install pytest
pytest -q
```

Contact/demo notes

- The Streamlit demo is at `src/app.py`; run `streamlit run src/app.py` and upload `data/prices.parquet` when prompted.

Comparison results (automatically generated)

After running `src/compare.py`, outputs are saved to `outputs/`. Example results from the demo run:

- Momentum (6-month lookback, top-10): CAGR=28.50%, Sharpe=1.16, Max Drawdown=-39.73%
- Mean-Reversion (20-day lookback, top-10): CAGR=16.29%, Sharpe=0.68, Max Drawdown=-54.07%

See `outputs/comparison.png` and `outputs/strategy_stats.csv` for full details.

**Demo**

Preview the strategy in action (animated):

![Cumulative Performance](outputs/cumulative.gif)

Quick demo steps:

- Open the Streamlit app: `streamlit run src/app.py` and upload `data/prices.parquet` (or use the default loaded file).
- Use sliders to change lookback and top-N, click `Run Backtest` and download the trade table or cumulative CSV.

See `PRESENTATION.md` for a short 2-minute walkthrough script and talking points you can use when presenting this project.

