import sys
from pathlib import Path
import streamlit as st
import pandas as pd

# make local src importable
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root / 'src'))

from strategy import generate_monthly_equal_weights
from backtest import run_backtest


st.set_page_config(page_title='Momentum Backtest Demo', layout='wide')
st.title('Momentum Backtest — Demo')

st.markdown('Upload a `prices.parquet` file or use the default dataset downloaded by the ingestion script.')

data_file = st.file_uploader('Upload prices.parquet (optional)', type=['parquet'])
if data_file is None:
    default_path = root / 'data' / 'prices.parquet'
    if default_path.exists():
        prices = pd.read_parquet(default_path)
        st.info(f'Loaded default data: {default_path}')
    else:
        st.warning('No default `prices.parquet` found. Upload a file or run the ingest script.')
        prices = None
else:
    prices = pd.read_parquet(data_file)

if prices is not None:
    col1, col2, col3 = st.columns([1,1,2])
    with col1:
        lookback = st.slider('Lookback (months)', 1, 12, 6)
        topn = st.slider('Top N', 1, 50, 10)
    with col2:
        cost = st.number_input('Transaction cost per turnover', value=0.0005, format="%.6f")
        sample_tickers = st.multiselect('Show tickers (sample)', list(prices.columns[:20]))
    with col3:
        if st.button('Run Backtest'):
            weights = generate_monthly_equal_weights(prices, lookback_months=lookback, top_n=topn)
            cum, stats = run_backtest(prices, weights, cost=cost)

            st.subheader('Performance')
            perf_cols = st.columns(4)
            perf_cols[0].metric('CAGR', f"{stats['CAGR']:.2%}")
            perf_cols[1].metric('Sharpe', f"{stats['Sharpe']:.2f}")
            perf_cols[2].metric('Max Drawdown', f"{stats['Max Drawdown']:.2%}")
            perf_cols[3].metric('Total Return', f"{stats['Total Return']:.2%}")

            st.subheader('Cumulative Portfolio Value')
            st.line_chart(cum)

            st.subheader('Trade Table (rebalances)')
            rebal = weights.loc[weights.sum(axis=1) > 0]
            trade_rows = []
            for d, row in rebal.iterrows():
                picks = row[row > 0]
                for t, w in picks.items():
                    trade_rows.append({'date': d, 'ticker': t, 'weight': float(w)})
            trade_df = pd.DataFrame(trade_rows).sort_values(['date','ticker'])
            st.dataframe(trade_df.head(200))

            csv = trade_df.to_csv(index=False).encode('utf-8')
            st.download_button('Download trade table CSV', data=csv, file_name='trade_table.csv')

            # allow user to save current cumulative series
            cum_df = cum.to_frame('cum')
            st.download_button('Download cumulative CSV', data=cum_df.to_csv().encode('utf-8'), file_name='cumulative.csv')

            st.success('Backtest complete — use the download buttons to save results.')
