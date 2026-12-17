# Streamlit Lab — Bitcoin (BTC-USD) Dashboard

This folder contains the solution to the Streamlit lab:

> Build a comprehensive, interactive Streamlit application that provides deep
> insights into Bitcoin price data through advanced visualisation and EDA.

## Files

| File | Purpose |
|---|---|
| `app.py` | Complete, runnable Streamlit application |
| `SEDS_Lab_SL_SOLVED.ipynb` | Solved notebook with the explanation and the full code |
| `requirements.txt` | Python dependencies |
| `data/cleaned_bitcoin_price.csv` | Historical BTCUSD snapshot (offline fallback) |

## Run it

```bash
cd StreamLit/SEDS_Lab_StreamLit
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

The app opens on <http://localhost:8501>.

## What the dashboard does

### 1. Dynamic data loading
- Live daily `BTC-USD` OHLCV data from **Yahoo Finance** (`yfinance`).
- Custom **date-range selector** in the sidebar.
- One-hour cache (`st.cache_data`) to avoid hitting the API on every rerun.
- If the API/network fails, the app automatically falls back to the bundled
  `data/cleaned_bitcoin_price.csv` snapshot and tells the user.
- Robust cleaning: MultiIndex flattening, numeric coercion, duplicate removal,
  missing-value handling, derived return/range/volume columns.

### 2. Descriptive statistics
- Summary table (`describe`, skewness, kurtosis, missing values).
- Distribution analysis with mean/median markers.
- Correlation matrix.
- Monthly seasonality.
- Rolling annualised volatility.
- KPI cards: last close, period return, high/low, volatility.

### 3. Interactive visualisations
- Plotly candlestick / line / area chart.
- Configurable moving averages (7/14/30/90/200 days).
- Volume panel.
- Daily-return bars.
- Rolling-volatility chart with adjustable window.
- All charts are interactive (zoom, pan, hover).

### 4. Machine learning
- **Linear Regression** or **Random Forest**.
- Features: OHLCV, return, lagged closes (1–14 days), moving averages,
  volume ratio and intraday range.
- Target: **next-day close**.
- Chronological train/test split (no shuffling).
- Metrics: MAE, RMSE, MAPE, R², train MAE.
- Actual-vs-predicted plot, residual histogram, feature importance/coefficients.
- Next-day point forecast with an approximate 95 % interval.

### 5. UX / engineering
- Tabbed interface: Price & Trends · Statistics · ML Forecast · Data.
- Tabs, columns, sidebar, expanders, spinners, status messages.
- Error handling at every data/model boundary.
- CSV download of the filtered dataset.
- Sidebar refresh button clears the cache.

## Design notes

- **Why filter after loading?** The full history is downloaded once (cached), and
  the date selector filters in memory. This keeps date changes instantaneous.
- **Why a fallback dataset?** A dashboard that crashes when the network is down is
  not robust. The fallback is clearly labelled in the UI.
- **Why chronological splitting?** Randomly shuffling time-series rows leaks
  future information into the training set and inflates the metrics.
- **Why is the forecast cautious?** Daily crypto prices are close to a random walk;
  the model is a teaching example, not a trading strategy.

## Quick test

```bash
python -m py_compile app.py
```

The app was also exercised with Streamlit's `AppTest` framework: initial load,
all four statistics modes, all three chart types, Linear Regression and Random
Forest, and the offline data source all run without exceptions.
