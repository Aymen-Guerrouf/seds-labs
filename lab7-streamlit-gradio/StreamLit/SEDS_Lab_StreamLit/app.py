"""
SEDS 2026 - Lab 7 (Part III)
Web Development for Data Science: Building a DS App with Streamlit

Challenge: a Bitcoin (BTC-USD) dashboard that provides
  1. dynamic data loading (Yahoo Finance, custom date range),
  2. descriptive statistics and EDA,
  3. interactive Plotly visualisations,
  4. a simple machine-learning model for next-day price prediction,
  5. robust error handling and a tabbed interface.

Run with:
    streamlit run app.py

The app works online (Yahoo Finance) and offline (bundled CSV snapshot in ./data).
"""

from __future__ import annotations

import math
from datetime import timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

# --------------------------------------------------------------------------- #
# Configuration
# --------------------------------------------------------------------------- #
st.set_page_config(
    page_title="BTC-USD Dashboard | SEDS Lab 7",
    page_icon="₿",
    layout="wide",
    initial_sidebar_state="expanded",
)

TICKER = "BTC-USD"
BASE_DIR = Path(__file__).resolve().parent
LOCAL_DATA_FILE = BASE_DIR / "data" / "cleaned_bitcoin_price.csv"

UP_COLOR = "#16c784"
DOWN_COLOR = "#ea3943"

FEATURES = [
    "open", "high", "low", "close", "volume",
    "ret_1",
    "close_lag_1", "close_lag_2", "close_lag_3",
    "close_lag_5", "close_lag_7", "close_lag_10", "close_lag_14",
    "ma_7", "ma_30", "ma_ratio",
    "vol_ma_7", "vol_ratio",
    "intraday_range",
]


# --------------------------------------------------------------------------- #
# Data loading / cleaning
# --------------------------------------------------------------------------- #
def _standardise(raw: pd.DataFrame) -> pd.DataFrame:
    """Turn a raw Yahoo/CSV frame into a clean, lower-case OHLCV frame."""
    df = raw.copy()

    # yfinance may return MultiIndex columns: ('Close', 'BTC-USD') -> 'Close'
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]
    df = df.rename(columns={"adj_close": "adj_close"})

    # Some CSVs contain a "price" header row; drop non-date index rows.
    if not isinstance(df.index, pd.DatetimeIndex):
        df.index = pd.to_datetime(df.index, errors="coerce", utc=True)
        df = df[~df.index.isna()]
        df.index = df.index.tz_localize(None)

    required = {"open", "high", "low", "close", "volume"}
    missing = required.difference(df.columns)
    if missing:
        raise ValueError(f"Missing required column(s): {', '.join(sorted(missing))}")

    for col in required.union({"adj_close"}).intersection(df.columns):
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df = (
        df[~df.index.duplicated(keep="last")]
        .sort_index()
        .dropna(subset=["close"])
    )
    df = df[df["close"] > 0]

    # Derived indicators used by the EDA and by the ML model.
    df["daily_return"] = df["close"].pct_change()
    df["log_return"] = np.log(df["close"]).diff()
    df["intraday_range"] = (df["high"] - df["low"]) / df["close"]
    df["typical_price"] = (df["high"] + df["low"] + df["close"]) / 3
    df["dollar_volume"] = df["close"] * df["volume"]
    df.index.name = "Date"

    return df


def _read_local_snapshot() -> pd.DataFrame:
    """Read the bundled historical snapshot (offline fallback)."""
    if not LOCAL_DATA_FILE.exists():
        raise FileNotFoundError(
            f"Local snapshot not found at {LOCAL_DATA_FILE}. "
            "Place cleaned_bitcoin_price.csv in the data/ folder or use live data."
        )
    raw = pd.read_csv(LOCAL_DATA_FILE, parse_dates=["Date"], index_col="Date")
    return _standardise(raw)


@st.cache_data(ttl=3600, show_spinner=False)
def load_market_data(source: str) -> tuple[pd.DataFrame, dict]:
    """
    Load BTC-USD data.

    source = "live"   -> Yahoo Finance (cached for one hour)
    source = "local"  -> bundled CSV snapshot

    The live path falls back to the snapshot if the network/API fails, so the
    dashboard always has something meaningful to show.
    """
    if source == "live":
        try:
            import yfinance as yf  # imported here so offline mode still starts

            raw = yf.download(
                TICKER,
                period="max",
                interval="1d",
                auto_adjust=False,
                progress=False,
                threads=False,
            )
            if raw is None or raw.empty:
                raise RuntimeError("Yahoo Finance returned an empty dataset.")
            data = _standardise(raw)
            return data, {
                "source": "Yahoo Finance (live)",
                "fallback": False,
                "message": f"Live daily {TICKER} data downloaded from Yahoo Finance.",
            }
        except Exception as exc:  # network down, rate limit, missing package...
            data = _read_local_snapshot()
            return data, {
                "source": "Bundled snapshot (fallback)",
                "fallback": True,
                "message": (
                    "Live data could not be downloaded, so the bundled historical "
                    f"snapshot is used instead. Reason: {type(exc).__name__}: {exc}"
                ),
            }

    data = _read_local_snapshot()
    return data, {
        "source": "Bundled snapshot",
        "fallback": False,
        "message": "Historical snapshot loaded from data/cleaned_bitcoin_price.csv.",
    }


# --------------------------------------------------------------------------- #
# Chart helpers
# --------------------------------------------------------------------------- #
def build_price_figure(data: pd.DataFrame, kind: str, ma_windows: list[int]) -> go.Figure:
    """Candlestick/line/area chart + moving averages + volume subplot."""
    fig = make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        row_heights=[0.76, 0.24],
        vertical_spacing=0.03,
        subplot_titles=("Price", "Volume"),
    )

    if kind == "Candlestick":
        fig.add_trace(
            go.Candlestick(
                x=data.index,
                open=data["open"],
                high=data["high"],
                low=data["low"],
                close=data["close"],
                name="OHLC",
                increasing_line_color=UP_COLOR,
                decreasing_line_color=DOWN_COLOR,
                increasing_fillcolor=UP_COLOR,
                decreasing_fillcolor=DOWN_COLOR,
            ),
            row=1, col=1,
        )
    elif kind == "Line":
        fig.add_trace(
            go.Scatter(
                x=data.index, y=data["close"], mode="lines",
                name="Close", line=dict(color="#f2a900", width=2),
            ),
            row=1, col=1,
        )
    else:  # Area
        fig.add_trace(
            go.Scatter(
                x=data.index, y=data["close"], mode="lines",
                name="Close", line=dict(color="#f2a900", width=2),
                fill="tozeroy", fillcolor="rgba(242,169,0,0.18)",
            ),
            row=1, col=1,
        )

    palette = ["#636efa", "#00cc96", "#ef553b", "#ab63fa"]
    for idx, window in enumerate(ma_windows):
        ma = data["close"].rolling(int(window)).mean()
        fig.add_trace(
            go.Scatter(
                x=data.index, y=ma, mode="lines",
                name=f"SMA {window}d",
                line=dict(width=1.4, color=palette[idx % len(palette)]),
            ),
            row=1, col=1,
        )

    volume_colors = np.where(data["close"] >= data["open"], UP_COLOR, DOWN_COLOR)
    fig.add_trace(
        go.Bar(
            x=data.index, y=data["volume"], name="Volume",
            marker_color=volume_colors, opacity=0.55,
        ),
        row=2, col=1,
    )

    fig.update_layout(
        height=650,
        hovermode="x unified",
        xaxis_rangeslider_visible=False,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
        margin=dict(l=10, r=10, t=50, b=10),
    )
    fig.update_yaxes(title_text="Price (USD)", row=1, col=1)
    fig.update_yaxes(title_text="Volume", row=2, col=1)
    return fig


def build_returns_figure(data: pd.DataFrame) -> go.Figure:
    """Daily percentage returns."""
    returns = data["daily_return"].dropna() * 100
    fig = go.Figure(
        go.Bar(
            x=returns.index,
            y=returns,
            name="Daily return",
            marker_color=np.where(returns >= 0, UP_COLOR, DOWN_COLOR),
        )
    )
    fig.add_hline(y=0, line_width=1, line_color="gray")
    fig.update_layout(
        height=300,
        title="Daily returns (%)",
        yaxis_title="Return (%)",
        margin=dict(l=10, r=10, t=50, b=10),
        showlegend=False,
    )
    return fig


def build_rolling_volatility(data: pd.DataFrame, window: int) -> go.Figure:
    """Annualised rolling volatility (std of daily returns * sqrt(365))."""
    vol = data["daily_return"].rolling(window).std() * math.sqrt(365) * 100
    fig = go.Figure(
        go.Scatter(
            x=vol.index, y=vol, mode="lines",
            line=dict(color="#ab63fa", width=2), name=f"{window}d volatility",
        )
    )
    fig.update_layout(
        height=350,
        title=f"Rolling annualised volatility ({window}-day window)",
        yaxis_title="Volatility (%)",
        margin=dict(l=10, r=10, t=50, b=10),
    )
    return fig


# --------------------------------------------------------------------------- #
# Machine-learning helpers
# --------------------------------------------------------------------------- #
def build_feature_frame(data: pd.DataFrame) -> pd.DataFrame:
    """
    Build a supervised learning table.

    Every row uses only information available at that date.
    The target is the NEXT day's close (shift(-1)), so the final row can be
    used to forecast tomorrow even though its target is unknown.
    """
    close = data["close"]
    volume = data["volume"]

    frame = pd.DataFrame(index=data.index)
    for col in ["open", "high", "low", "close", "volume"]:
        frame[col] = data[col]

    frame["ret_1"] = close.pct_change()
    for lag in (1, 2, 3, 5, 7, 10, 14):
        frame[f"close_lag_{lag}"] = close.shift(lag)

    frame["ma_7"] = close.rolling(7).mean()
    frame["ma_30"] = close.rolling(30).mean()
    frame["ma_ratio"] = close / frame["ma_30"]
    frame["vol_ma_7"] = volume.rolling(7).mean()
    frame["vol_ratio"] = volume / frame["vol_ma_7"].replace(0, np.nan)
    frame["intraday_range"] = (data["high"] - data["low"]) / close

    frame["target"] = close.shift(-1)

    frame = frame.replace([np.inf, -np.inf], np.nan)
    # Keep the last row (target = NaN) because it is the row we forecast from.
    frame = frame.dropna(subset=FEATURES)
    return frame


def train_and_forecast(data: pd.DataFrame, model_name: str, test_size: float) -> dict:
    """Fit a chronological train/test split and forecast the next close."""
    frame = build_feature_frame(data)
    labelled = frame[frame["target"].notna()]

    if len(labelled) < 40:
        raise ValueError(
            f"Not enough rows for modelling ({len(labelled)} usable rows). "
            "Select a longer date range (at least ~80 days, because the 30-day "
            "moving average consumes the first month)."
        )

    split = int(len(labelled) * (1.0 - test_size))
    if split < 20 or (len(labelled) - split) < 5:
        raise ValueError("The selected train/test split is too small; widen the date range.")

    X_train = labelled[FEATURES].iloc[:split]
    y_train = labelled["target"].iloc[:split]
    X_test = labelled[FEATURES].iloc[split:]
    y_test = labelled["target"].iloc[split:]

    if model_name == "Random Forest":
        model = RandomForestRegressor(
            n_estimators=300,
            max_depth=8,
            min_samples_leaf=3,
            random_state=42,
            n_jobs=-1,
        )
    else:
        model = LinearRegression()

    model.fit(X_train, y_train)
    pred_train = model.predict(X_train)
    pred_test = model.predict(X_test)

    residuals = y_test.to_numpy() - pred_test
    residual_std = float(np.std(residuals, ddof=1)) if len(residuals) > 1 else 0.0

    # The final feature row has no target: use it to predict tomorrow.
    next_features = frame[FEATURES].iloc[[-1]]
    next_date = frame.index[-1] + pd.Timedelta(days=1)
    forecast = float(model.predict(next_features)[0])

    metrics = {
        "MAE": float(mean_absolute_error(y_test, pred_test)),
        "RMSE": float(math.sqrt(mean_squared_error(y_test, pred_test))),
        "R2": float(r2_score(y_test, pred_test)),
        "MAPE": float(np.mean(np.abs((y_test.to_numpy() - pred_test) / y_test.to_numpy())) * 100),
        "train_MAE": float(mean_absolute_error(y_train, pred_train)),
        "residual_std": residual_std,
    }

    if hasattr(model, "feature_importances_"):
        importance = pd.Series(model.feature_importances_, index=FEATURES).sort_values()
        importance_kind = "Random Forest feature importance"
    else:
        importance = pd.Series(model.coef_, index=FEATURES).sort_values(key=np.abs)
        importance_kind = "Linear-regression coefficient (signed)"

    return {
        "model": model,
        "frame": frame,
        "test_index": y_test.index,
        "y_test": y_test,
        "pred_test": pred_test,
        "metrics": metrics,
        "forecast": forecast,
        "forecast_date": next_date,
        "last_close": float(data["close"].iloc[-1]),
        "last_date": data.index[-1],
        "importance": importance,
        "importance_kind": importance_kind,
    }


# --------------------------------------------------------------------------- #
# Sidebar - data source and date range
# --------------------------------------------------------------------------- #
st.sidebar.title("₿ BTC Dashboard")
st.sidebar.caption("SEDS Lab 7 · Streamlit")

source_label = st.sidebar.radio(
    "Data source",
    ["Live · Yahoo Finance", "Local snapshot"],
    help=(
        "Live data is downloaded from Yahoo Finance and cached for one hour. "
        "If the download fails, the bundled historical CSV is used automatically."
    ),
)

if st.sidebar.button("🔄 Refresh data", width="stretch"):
    load_market_data.clear()
    # Force the ML tab to retrain on the refreshed data as well.
    st.session_state.pop("ml_config", None)
    st.session_state.pop("ml_results", None)
    st.rerun()

source = "live" if source_label.startswith("Live") else "local"

with st.spinner("Loading BTC-USD market data..."):
    try:
        full_df, meta = load_market_data(source)
    except Exception as exc:
        st.error(f"Could not load any data: {type(exc).__name__}: {exc}")
        st.stop()

if full_df.empty:
    st.error("The loaded dataset is empty. Try another data source or date range.")
    st.stop()

if meta["fallback"]:
    st.sidebar.warning(meta["message"])
elif source == "local":
    st.sidebar.info(meta["message"])
else:
    st.sidebar.success(meta["message"])

st.sidebar.divider()

min_date = full_df.index.min().date()
max_date = full_df.index.max().date()

# Default view: the last two years of available data.
default_start = max(min_date, max_date - timedelta(days=730))
date_key = f"date_range_{source}"

if date_key not in st.session_state:
    st.session_state[date_key] = (default_start, max_date)

selected_range = st.sidebar.date_input(
    "Date range",
    min_value=min_date,
    max_value=max_date,
    key=date_key,
    help="Pick the start and end date of the analysis window.",
)

# date_input returns a 1-tuple while the user is still choosing the second date.
if isinstance(selected_range, (tuple, list)) and len(selected_range) == 2:
    start_date, end_date = selected_range
else:
    start_date, end_date = default_start, max_date

if start_date >= end_date:
    st.sidebar.error("The start date must be before the end date.")
    st.stop()

df = full_df.loc[str(start_date):str(end_date)].copy()

if len(df) < 2:
    st.error(
        f"Only {len(df)} row(s) in the selected range "
        f"({start_date} → {end_date}). Please widen the date range."
    )
    st.stop()

st.sidebar.caption(
    f"Rows in view: **{len(df):,}**  \n"
    f"Available: {min_date} → {max_date}"
)

ma_windows = st.sidebar.multiselect(
    "Moving averages (days)",
    options=[7, 14, 30, 90, 200],
    default=[7, 30],
    help="Simple moving averages overlaid on the price chart.",
)

# --------------------------------------------------------------------------- #
# Header + KPI cards
# --------------------------------------------------------------------------- #
st.title("₿ Bitcoin Market Dashboard")
st.caption(
    f"Interactive EDA and next-day forecasting for **{TICKER}** · "
    f"{meta['source']} · {start_date} → {end_date}"
)

last_close = float(df["close"].iloc[-1])
prev_close = float(df["close"].iloc[-2])
change = last_close - prev_close
change_pct = change / prev_close if prev_close else float("nan")
period_return = last_close / float(df["close"].iloc[0]) - 1.0
volatility = float(df["daily_return"].std() * math.sqrt(365))

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric(
    "Last close",
    f"${last_close:,.2f}",
    f"{change:+,.2f} USD ({change_pct:+.2%})",
)
k2.metric("Period return", f"{period_return:+.2%}")
k3.metric("Period high", f"${df['high'].max():,.2f}")
k4.metric("Period low", f"${df['low'].min():,.2f}")
k5.metric("Annualised volatility", f"{volatility:.1%}" if np.isfinite(volatility) else "n/a")

st.divider()

# --------------------------------------------------------------------------- #
# Tabs
# --------------------------------------------------------------------------- #
tab_price, tab_stats, tab_ml, tab_data = st.tabs(
    ["📈 Price & Trends", "📊 Statistics", "🤖 ML Forecast", "🗂️ Data"]
)

# ------------------------------- Price tab -------------------------------- #
with tab_price:
    controls = st.columns([1.2, 2.0])
    with controls[0]:
        chart_kind = st.radio(
            "Chart type",
            ["Candlestick", "Line", "Area"],
            horizontal=True,
            key="price_chart_kind",
        )
    with controls[1]:
        st.caption(
            "Hover over the chart for exact values. The lower panel shows traded volume; "
            "green/red bars follow the daily direction."
        )

    st.plotly_chart(
        build_price_figure(df, chart_kind, ma_windows),
        width="stretch",
        key="price_main_chart",
    )

    left, right = st.columns(2)
    with left:
        st.plotly_chart(
            build_returns_figure(df), width="stretch", key="price_returns_chart"
        )
    with right:
        window = st.slider(
            "Volatility window (days)",
            min_value=7,
            max_value=min(180, max(7, len(df) - 1)),
            value=min(30, max(7, len(df) - 1)),
            step=1,
            key="vol_window_price_tab",
        )
        st.plotly_chart(
            build_rolling_volatility(df, window),
            width="stretch",
            key="price_rolling_vol_chart",
        )

    with st.expander("How to read this tab"):
        st.markdown(
            """
            * **Candlesticks** show open, high, low and close for each day.
            * **Moving averages** smooth short-term noise: a price above a rising
              long MA is usually read as a bullish trend, below a falling MA as bearish.
            * **Volume** confirms moves: a breakout on high volume is considered stronger.
            * **Daily returns** are symmetric around zero most of the time; large bars
              indicate volatile days.
            * **Rolling volatility** is the standard deviation of daily returns
              annualised with `sqrt(365)`, because crypto trades every day.
            """
        )

# ------------------------------ Statistics tab ---------------------------- #
with tab_stats:
    st.subheader("Descriptive statistics")
    numeric_cols = [
        "open", "high", "low", "close", "volume",
        "daily_return", "intraday_range",
    ]
    stats = df[numeric_cols].describe().T
    stats["skew"] = df[numeric_cols].skew()
    stats["kurtosis"] = df[numeric_cols].kurtosis()
    stats["missing"] = df[numeric_cols].isna().sum()
    st.dataframe(stats.round(4), width="stretch", key="stats_table")
    st.caption(
        "Skewness > 0 means a longer right tail; kurtosis > 3 indicates fat tails "
        "(extreme moves happen more often than under a normal distribution)."
    )

    st.divider()
    analysis = st.radio(
        "Analysis type",
        ["Distribution", "Correlation", "Monthly seasonality", "Rolling volatility"],
        horizontal=True,
        key="stats_analysis",
    )

    if analysis == "Distribution":
        col = st.selectbox(
            "Column to analyse",
            ["close", "open", "high", "low", "volume", "daily_return", "intraday_range"],
            key="dist_col",
        )
        series = df[col].dropna()
        if col == "daily_return":
            series = series * 100
            x_label = "Daily return (%)"
        else:
            x_label = col.replace("_", " ").title()

        fig = px.histogram(
            series,
            nbins=60,
            marginal="box",
            title=f"Distribution of {x_label}",
            labels={"value": x_label},
        )
        fig.add_vline(
            x=float(series.mean()), line_dash="dash", line_color="orange",
            annotation_text="mean", annotation_position="top",
        )
        fig.add_vline(
            x=float(series.median()), line_dash="dot", line_color="cyan",
            annotation_text="median", annotation_position="bottom",
        )
        fig.update_layout(
            height=450, showlegend=False,
            yaxis_title="Frequency", margin=dict(l=10, r=10, t=50, b=10),
        )
        st.plotly_chart(fig, width="stretch", key="stats_distribution_chart")

        c1, c2, c3 = st.columns(3)
        c1.metric("Mean", f"{series.mean():,.4f}")
        c2.metric("Median", f"{series.median():,.4f}")
        c3.metric("Std. deviation", f"{series.std():,.4f}")

    elif analysis == "Correlation":
        corr_cols = [
            "open", "high", "low", "close", "volume",
            "daily_return", "intraday_range",
        ]
        corr = df[corr_cols].corr(numeric_only=True)
        fig = px.imshow(
            corr,
            text_auto=".2f",
            color_continuous_scale="RdBu_r",
            zmin=-1,
            zmax=1,
            aspect="auto",
            title="Correlation matrix (Pearson)",
        )
        fig.update_layout(height=520, margin=dict(l=10, r=10, t=50, b=10))
        st.plotly_chart(fig, width="stretch", key="stats_correlation_chart")
        st.caption(
            "OHLC prices are almost perfectly correlated with each other by construction. "
            "Look at `volume`, `daily_return` and `intraday_range` for less trivial relationships."
        )

    elif analysis == "Monthly seasonality":
        monthly = df.copy()
        monthly["month"] = monthly.index.month
        month_names = [
            "Jan", "Feb", "Mar", "Apr", "May", "Jun",
            "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
        ]
        agg = (
            monthly.groupby("month")["daily_return"]
            .agg(["mean", "std", "count"])
            .reindex(range(1, 13))
        )
        agg.index = month_names
        fig = go.Figure(
            go.Bar(
                x=agg.index,
                y=agg["mean"] * 100,
                marker_color=np.where(agg["mean"].fillna(0) >= 0, UP_COLOR, DOWN_COLOR),
                error_y=dict(type="data", array=agg["std"] * 100, visible=True),
                name="Mean daily return",
            )
        )
        fig.update_layout(
            height=420,
            title="Average daily return by calendar month (±1 std)",
            yaxis_title="Mean daily return (%)",
            xaxis_title="Month",
            margin=dict(l=10, r=10, t=50, b=10),
            showlegend=False,
        )
        st.plotly_chart(fig, width="stretch", key="stats_monthly_chart")
        st.dataframe(
            agg.rename(columns={"mean": "mean_daily_return", "std": "std_daily_return"})
            .round(5),
            width="stretch",
            key="stats_monthly_table",
        )
        st.caption(
            "Seasonality is descriptive only: the number of years available is small, "
            "so month-to-month differences can easily be noise."
        )

    else:  # Rolling volatility
        window = st.slider(
            "Rolling window (days)",
            min_value=7,
            max_value=min(180, max(7, len(df) - 1)),
            value=min(30, max(7, len(df) - 1)),
            step=1,
            key="vol_window_stats_tab",
        )
        st.plotly_chart(
            build_rolling_volatility(df, window),
            width="stretch",
            key="stats_rolling_vol_chart",
        )
        vol_series = df["daily_return"].rolling(window).std() * math.sqrt(365)
        c1, c2, c3 = st.columns(3)
        c1.metric("Current", f"{vol_series.iloc[-1]:.1%}")
        c2.metric("Minimum", f"{vol_series.min():.1%}")
        c3.metric("Maximum", f"{vol_series.max():.1%}")
        st.caption(
            "Volatility clusters: calm and turbulent periods tend to arrive in groups, "
            "which is why risk models use rolling windows."
        )

# ------------------------------- ML tab ----------------------------------- #
with tab_ml:
    st.subheader("Next-day close prediction")
    st.markdown(
        """
        A **supervised regression** model is trained on the selected window:

        * **Features** – OHLCV, 1-day return, lagged closes (1, 2, 3, 5, 7, 10, 14 days),
          7/30-day moving averages, volume ratio and intraday range.
        * **Target** – the **next day's closing price** (`close.shift(-1)`).
        * **Split** – chronological: the first 80 % (adjustable) is used for training and
          the most recent 20 % for testing. Time-series data is never shuffled.
        """
    )

    c1, c2, c3 = st.columns([1.2, 1.2, 0.8])
    with c1:
        model_name = st.selectbox(
            "Model", ["Linear Regression", "Random Forest"], key="ml_model"
        )
    with c2:
        test_size = st.slider(
            "Test-set fraction", 0.10, 0.40, 0.20, 0.05, key="ml_test_size"
        )
    with c3:
        st.write("")
        st.write("")
        retrain = st.button("🚀 Train model", width="stretch", type="primary")

    ml_config = (
        source,
        str(start_date),
        str(end_date),
        model_name,
        float(test_size),
        len(df),
        float(df["close"].iloc[-1]),
    )
    needs_training = (
        retrain
        or st.session_state.get("ml_config") != ml_config
        or "ml_results" not in st.session_state
    )

    if needs_training:
        with st.spinner(f"Training {model_name} and forecasting..."):
            try:
                st.session_state["ml_results"] = train_and_forecast(
                    df, model_name, test_size
                )
                st.session_state["ml_config"] = ml_config
            except Exception as exc:
                st.session_state["ml_results"] = None
                st.session_state["ml_config"] = ml_config
                st.session_state["ml_error"] = f"{type(exc).__name__}: {exc}"

    results = st.session_state.get("ml_results")

    if results is None:
        st.error(
            "The model could not be trained. "
            f"{st.session_state.get('ml_error', 'Unknown error.')}"
        )
    else:
        m = results["metrics"]
        forecast = results["forecast"]
        last_close_ml = results["last_close"]
        forecast_delta = forecast / last_close_ml - 1.0

        f1, f2, f3, f4 = st.columns(4)
        f1.metric(
            "Next-day forecast",
            f"${forecast:,.2f}",
            f"{forecast_delta:+.2%} vs last close",
        )
        f2.metric("Test MAE", f"${m['MAE']:,.2f}")
        f3.metric("Test RMSE", f"${m['RMSE']:,.2f}")
        f4.metric("Test R²", f"{m['R2']:.3f}")

        st.caption(
            f"Forecast for **{results['forecast_date'].date()}** "
            f"(last observation: {results['last_date'].date()}, "
            f"close = ${last_close_ml:,.2f}). "
            f"Approximate 95 % interval: "
            f"${forecast - 1.96 * m['residual_std']:,.2f} – "
            f"${forecast + 1.96 * m['residual_std']:,.2f} "
            f"(based on test-residual spread)."
        )

        fig = go.Figure()
        fig.add_trace(
            go.Scatter(
                x=results["test_index"], y=results["y_test"],
                mode="lines", name="Actual close",
                line=dict(color="#f2a900", width=2),
            )
        )
        fig.add_trace(
            go.Scatter(
                x=results["test_index"], y=results["pred_test"],
                mode="lines", name="Predicted close",
                line=dict(color="#636efa", width=2, dash="dash"),
            )
        )
        fig.update_layout(
            height=430,
            title="Actual vs predicted close on the test period",
            yaxis_title="Price (USD)",
            hovermode="x unified",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0),
            margin=dict(l=10, r=10, t=60, b=10),
        )
        st.plotly_chart(fig, width="stretch", key="ml_predictions_chart")

        left, right = st.columns([1.1, 1.0])
        with left:
            st.markdown("#### Error metrics")
            metric_table = pd.DataFrame(
                {
                    "Metric": ["MAE (USD)", "RMSE (USD)", "MAPE (%)", "R²", "Train MAE (USD)"],
                    "Value": [
                        f"{m['MAE']:,.2f}",
                        f"{m['RMSE']:,.2f}",
                        f"{m['MAPE']:.2f}",
                        f"{m['R2']:.4f}",
                        f"{m['train_MAE']:,.2f}",
                    ],
                }
            )
            st.dataframe(
                metric_table,
                hide_index=True,
                width="stretch",
                key="ml_metrics_table",
            )
            st.caption(
                "MAE/RMSE are in USD. R² can be negative when the model is worse than "
                "predicting the test-set mean."
            )

            st.markdown("#### Model diagnostics")
            residuals = results["y_test"].to_numpy() - results["pred_test"]
            fig_res = px.histogram(
                residuals, nbins=40,
                title="Test residuals (actual − predicted)",
                labels={"value": "Residual (USD)"},
            )
            fig_res.add_vline(x=0, line_dash="dash", line_color="gray")
            fig_res.update_layout(
                height=280, showlegend=False, margin=dict(l=10, r=10, t=50, b=10)
            )
            st.plotly_chart(fig_res, width="stretch", key="ml_residuals_chart")

        with right:
            st.markdown(f"#### {results['importance_kind']}")
            imp = results["importance"]
            # Show the 12 most influential features (absolute magnitude).
            top = imp.reindex(imp.abs().sort_values().index).tail(12)
            fig_imp = go.Figure(
                go.Bar(
                    x=top.values,
                    y=top.index,
                    orientation="h",
                    marker_color=np.where(top.values >= 0, "#636efa", "#ef553b"),
                )
            )
            fig_imp.update_layout(
                height=420,
                xaxis_title="Importance / coefficient",
                margin=dict(l=10, r=10, t=20, b=10),
            )
            st.plotly_chart(fig_imp, width="stretch", key="ml_importance_chart")

        with st.expander("⚠️ Model limitations — read this before trusting the forecast"):
            st.markdown(
                """
                * This is a **teaching model**, not a trading system. Daily crypto prices are
                  close to a random walk, so a high R² on a short test window can be luck.
                * The forecast is a **point estimate**; the residual-based interval is only
                  approximate and assumes errors are roughly stable.
                * Lagged prices and moving averages are highly collinear, which makes linear
                  coefficients unstable and hard to interpret.
                * The model uses only past prices/volume: no news, macro data, on-chain
                  metrics or sentiment.
                * Always evaluate with **walk-forward validation** and transaction costs
                  before using such a model in practice.
                """
            )

# ------------------------------ Data tab ---------------------------------- #
with tab_data:
    st.subheader("Filtered dataset")
    st.caption(
        f"{len(df):,} rows · {df.index.min().date()} → {df.index.max().date()} · "
        f"source: {meta['source']}"
    )
    st.dataframe(df.tail(500), width="stretch", key="raw_data_table")

    st.download_button(
        "⬇️ Download filtered data as CSV",
        data=df.to_csv().encode("utf-8"),
        file_name=f"btc_usd_{start_date}_{end_date}.csv",
        mime="text/csv",
    )

    with st.expander("Column dictionary"):
        st.markdown(
            """
            | Column | Meaning |
            |---|---|
            | `open`, `high`, `low`, `close` | Daily OHLC prices in USD |
            | `volume` | Traded volume reported by the source |
            | `daily_return` | `close.pct_change()` |
            | `log_return` | `log(close).diff()` |
            | `intraday_range` | `(high - low) / close` |
            | `typical_price` | `(high + low + close) / 3` |
            | `dollar_volume` | `close * volume` |
            """
        )

    with st.expander("Data-source notes"):
        st.write(meta["message"])
        st.write(
            "Yahoo Finance daily candles are cached for one hour. The bundled snapshot "
            "is the cleaned BTCUSD dataset produced in Lab 4 and is used only as a "
            "fallback when the live request fails."
        )

st.divider()
st.caption(
    "Educational dashboard — not financial advice. "
    "Built with Streamlit, Plotly and scikit-learn for SEDS Lab 7."
)
