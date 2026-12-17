# SEDS Lab 7 — Solutions and Explanations

This document explains **both** labs in this folder:

1. **Streamlit lab** — a Bitcoin (BTC-USD) analytics dashboard.
2. **Gradio lab** — a progressive notebook: `gr.Interface`, `gr.Blocks`, events,
   `gr.State`, a chatbot, live Plotly filtering and image processing.

The actual deliverables are:

```
SEDS_LAB7/
├── StreamLit/SEDS_Lab_StreamLit/
│   ├── app.py                         # complete, runnable Streamlit app
│   ├── SEDS_Lab_SL_SOLVED.ipynb       # solved notebook + explanation
│   ├── requirements.txt
│   ├── README.md
│   └── data/cleaned_bitcoin_price.csv # offline fallback
└── Gradio/SEDS_Lab_Gradio/
    ├── SEDS_Lab_GR.ipynb              # original lab
    └── SEDS_Lab_GR_SOLVED.ipynb       # every challenge solved + explanations
```

---

# Part 1 — Streamlit lab

## 1.1 The question

The lab asks for a comprehensive, interactive Streamlit application that gives
deep insight into Bitcoin price data. The specification has four groups:

### Dashboard components

1. **Dynamic data loading**
   * fetch real-time Bitcoin prices,
   * let the user choose a custom date range.
2. **Analysis modules**
   * descriptive statistics.
3. **Interactive visualisations**
   * price-trend analysis,
   * advanced statistical visualisations.
4. **Machine learning**
   * a simple prediction model.

### Key development requirements

1. **Data management**
   * robust loading,
   * handle retrieval errors,
   * preprocess the Bitcoin data.
2. **Interactive components**
   * dynamic date-range selectors,
   * several analysis-type options,
   * a tabbed interface.
3. **Visualisation techniques**
   * Plotly interactive charts,
   * multiple visualisation types,
   * correlation and trend analysis.

## 1.2 The solution at a glance

The app is a single Streamlit script, `app.py`, organised into small sections:

| Section | Responsibility |
|---|---|
| Configuration | page config, colours, feature list |
| Loading / cleaning | `_standardise`, `_read_local_snapshot`, `load_market_data` |
| Chart helpers | price, returns, rolling volatility |
| ML helpers | feature engineering, training, forecasting |
| Sidebar | source, refresh, date range, moving averages |
| Tabs | Price & Trends · Statistics · ML Forecast · Data |

Data flow:

```
Yahoo Finance (yfinance) ──┐
                           ├──> _standardise() ──> cached DataFrame ──> date filter
bundled CSV (fallback) ────┘                                             │
                                                                         ├─> KPI cards
                                                                         ├─> Plotly EDA
                                                                         └─> feature frame ──> ML ──> forecast
```

## 1.3 Requirement-by-requirement explanation

### (1) Dynamic data loading

**Live data.** `load_market_data("live")` calls

```python
yf.download(TICKER, period="max", interval="1d", auto_adjust=False,
            progress=False, threads=False)
```

`period="max"` downloads the full available history once. The result is wrapped in

```python
@st.cache_data(ttl=3600, show_spinner=False)
```

so moving a slider or switching tabs does **not** hit Yahoo Finance again. The
cache expires after one hour; the sidebar also has a **Refresh data** button that
calls `load_market_data.clear()`.

**Custom date range.** The sidebar shows

```python
st.sidebar.date_input("Date range", min_value=min_date, max_value=max_date, ...)
```

and the selected dates filter the cached DataFrame in memory:

```python
df = full_df.loc[str(start_date):str(end_date)].copy()
```

Because no new request is made, changing the date range is instantaneous.

**Why download everything first?** If the app downloaded only the selected range,
every date change would trigger a new API call. Downloading once and filtering in
memory is faster and avoids rate limits.

### (2) Handling retrieval errors

The live path is wrapped in `try/except`:

```python
try:
    raw = yf.download(...)
    ...
except Exception as exc:
    data = _read_local_snapshot()
    return data, {"fallback": True, "message": ...}
```

If Yahoo Finance is down, rate-limited, or `yfinance` is not installed, the app
falls back to the cleaned Lab 4 snapshot (`data/cleaned_bitcoin_price.csv`) and
shows a warning in the sidebar. The dashboard stays usable instead of crashing.

The user can also explicitly select **Local snapshot** to work offline.

### (3) Preprocessing

`_standardise()` performs the cleaning that the raw data needs:

* newer `yfinance` versions return **MultiIndex columns** such as
  `("Close", "BTC-USD")`; the code flattens them with
  `df.columns.get_level_values(0)`;
* column names are lower-cased and spaces replaced by underscores;
* OHLCV columns are coerced to numeric with `pd.to_numeric(errors="coerce")`;
* duplicate dates are removed (`keep="last"`);
* rows with a missing/non-positive close are dropped;
* dates are sorted;
* derived columns are added:
  * `daily_return = close.pct_change()`,
  * `log_return`,
  * `intraday_range = (high - low) / close`,
  * `typical_price`, `dollar_volume`.

These derived columns feed both the EDA and the ML model.

### (4) Descriptive statistics

The **Statistics** tab shows a table built from

```python
df[numeric_cols].describe().T
stats["skew"]     = df[numeric_cols].skew()
stats["kurtosis"] = df[numeric_cols].kurtosis()
stats["missing"]  = df[numeric_cols].isna().sum()
```

It also provides a radio selector with four analysis modes:

1. **Distribution** — histogram + box marginal, mean and median lines, mean/
   median/std metrics.
2. **Correlation** — Plotly heatmap of OHLCV, returns and intraday range
   (`px.imshow`, `zmin=-1`, `zmax=1`).
3. **Monthly seasonality** — average daily return per calendar month with ±1 std
   error bars. The code warns that the number of years is small, so seasonality is
   descriptive only.
4. **Rolling volatility** — annualised rolling standard deviation
   (`std * sqrt(365)`), with an adjustable window and current/min/max metrics.

The KPI row at the top summarises the selected period:

* last close and daily change,
* period return,
* period high/low,
* annualised volatility.

### (5) Interactive price visualisations

The **Price & Trends** tab offers three chart types:

* **Candlestick** — open/high/low/close, green/red candles;
* **Line** — closing price;
* **Area** — closing price with a filled area.

A sidebar multiselect adds simple moving averages (7/14/30/90/200 days). A second
subplot shows volume, coloured by the daily direction. The charts are built with
`plotly.graph_objects` and `make_subplots`, then rendered with
`st.plotly_chart`, so the user can zoom, pan, hover and toggle traces.

Below the main chart:

* daily returns as a green/red bar chart,
* a rolling-volatility chart with an adjustable window.

### (6) The machine-learning model

The lab asks for “a simple machine learning prediction model”. The app implements
a **next-day close forecaster**.

**Features** (`build_feature_frame`):

* today's open, high, low, close, volume;
* today's return;
* lagged closes: 1, 2, 3, 5, 7, 10 and 14 days;
* 7-day and 30-day moving averages, plus `close / MA30`;
* volume relative to its 7-day average;
* intraday range `(high - low) / close`.

**Target:**

```python
frame["target"] = close.shift(-1)
```

So each row uses only information known on that day to predict the **next** day.

**Chronological split:**

```python
split = int(len(labelled) * (1.0 - test_size))
X_train = labelled[FEATURES].iloc[:split]
X_test  = labelled[FEATURES].iloc[split:]
```

The rows are **not shuffled**. Shuffling time-series rows would let the model see
the future during training and would produce artificially good metrics.

**Models:**

* `LinearRegression()` — interpretable baseline;
* `RandomForestRegressor(n_estimators=300, max_depth=8, ...)` — captures non-linear
  interactions.

**Metrics:** MAE, RMSE, MAPE, R² on the test period, plus train MAE.

**Forecast:** the last feature row (whose target is unknown) is passed to the
fitted model. The app shows the point forecast, the change versus the last close,
and an approximate 95 % interval based on the spread of test residuals.

**Visual diagnostics:**

* actual vs predicted close on the test period;
* histogram of test residuals;
* feature importances (Random Forest) or signed coefficients (Linear Regression).

**Limitations are stated in the UI:** daily crypto prices are close to a random
walk; a high R² on a short window can be luck; the model uses only past prices and
volume; a real system would need walk-forward validation and transaction costs.

### (7) Tabbed interface and UX

The app uses four top-level tabs:

```
📈 Price & Trends | 📊 Statistics | 🤖 ML Forecast | 🗂️ Data
```

Other UI elements:

* sidebar with source, refresh, date range, moving averages;
* `st.columns` for KPI cards and side-by-side charts;
* `st.expander` for explanations, the column dictionary and model limitations;
* `st.spinner` while data loads or the model trains;
* `st.error`, `st.warning`, `st.info`, `st.success` for status messages;
* `st.download_button` to export the filtered data;
* `st.metric` cards for quick numbers.

### (8) Error handling checklist

| Failure | Handling |
|---|---|
| Yahoo Finance unreachable | fall back to bundled CSV, warn the user |
| `yfinance` not installed | same fallback (`ImportError` is caught) |
| empty dataset | `st.error` + `st.stop()` |
| date range with < 2 rows | `st.error` asking for a wider range |
| start date ≥ end date | sidebar error + stop |
| fewer than 40 ML rows | `ValueError` shown in the ML tab |
| train/test split too small | `ValueError` shown |
| plotting NaNs | dropped before plotting/modelling |

## 1.4 How to run the Streamlit app

```bash
cd StreamLit/SEDS_Lab_StreamLit
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Open <http://localhost:8501>. Use the sidebar to switch between live data and the
local snapshot; the app works offline with the snapshot.

## 1.5 Validation

The app was tested with Streamlit's `AppTest` harness:

* initial load with live Yahoo Finance data;
* all four statistics modes;
* all three price-chart types;
* Linear Regression and Random Forest predictions;
* switching to the offline snapshot.

No exceptions were raised. `python -m py_compile app.py` also passes.

> Prices and forecasts are live calculations; the numbers you see depend on the
> date you run the app. The bundled CSV ends on 2020-11-28.

---

# Part 2 — Gradio lab

The Gradio notebook is progressive: each section introduces one concept, then a
challenge asks you to apply it. The solved notebook fills every empty challenge
cell and adds a short explanation after each solution.

> **Version note.** The solutions target **Gradio 5/6**. In Gradio 5/6,
> `gr.Chatbot` uses the *messages* format:
> `{"role": "user", "content": ...}`. The old tuple format
> (`[[user, bot], ...]`) is deprecated/removed. The notebook also fixes a syntax
> error in the first demo (`demo.launch)` → `demo.launch()`).

## Challenge 1 — Real data lookup (Iris)

### Question
Load the Iris dataset, write `get_iris_row(row_num)` that returns one row as a
dictionary, and wrap it in a `gr.Interface` using `gr.Number` for input and
`gr.Label`/`gr.JSON` for output.

### Solution

```python
def get_iris_row(row_num):
    if row_num is None or pd.isna(row_num):
        return {"error": "Please enter a row number."}
    try:
        row_num = int(row_num)
    except (TypeError, ValueError):
        return {"error": "The row index must be an integer."}
    if not 0 <= row_num < len(iris_df):
        return {"error": f"Row index must be between 0 and {len(iris_df) - 1}."}
    row = iris_df.iloc[row_num]
    return {
        "row_index": row_num,
        "sepal_length": float(row["sepal_length"]),
        "sepal_width": float(row["sepal_width"]),
        "petal_length": float(row["petal_length"]),
        "petal_width": float(row["petal_width"]),
        "species": str(row["species"]),
    }

demo = gr.Interface(
    fn=get_iris_row,
    inputs=gr.Number(label="Row index (0–149)", precision=0,
                     minimum=0, maximum=149),
    outputs=gr.JSON(label="Row data"),
    examples=[[0], [75], [149]],
)
demo.launch()
```

### Explanation
* `gr.Interface(fn, inputs, outputs)` is the fastest way to wrap a Python function.
* `gr.Number(precision=0)` restricts the input to integers; `minimum`/`maximum`
  restrict the range.
* **Cast to `int`.** Gradio can send `5.0`; `iris_df.iloc[5.0]` raises
  `TypeError`. `int(row_num)` fixes it.
* **Bounds-check first.** Otherwise an out-of-range index raises `IndexError` and
  the app shows a traceback.
* `.iloc` is positional indexing: row `0` is the first row, which is what the
  challenge asks for.
* Returning a dictionary with an `"error"` key keeps the UI alive after bad input.
* `gr.JSON` renders the dictionary in a readable, structured way.

**Gotcha:** if you include the `species` column in a mean (Challenge 3), pandas
will raise because it is text. Only numeric columns should be offered.

## Challenge 2 — Recreate the lookup with `gr.Blocks`

### Question
Recreate Challenge 1 with `gr.Blocks`, a `gr.Row` layout, a `gr.Number`, a
`gr.JSON`, and a `gr.Button` whose `.click` event calls the function.

### Solution

```python
with gr.Blocks(title="Iris Row Lookup — Blocks") as iris_blocks:
    gr.Markdown("## 🌸 Iris Row Lookup with `gr.Blocks`")
    with gr.Row():
        row_input = gr.Number(label="Row index (0–149)", precision=0,
                              minimum=0, maximum=149, value=0)
        row_output = gr.JSON(label="Row data")
    lookup_btn = gr.Button("Look up row", variant="primary")
    lookup_btn.click(fn=get_iris_row, inputs=row_input, outputs=row_output)

iris_blocks.launch()
```

### Explanation
* `gr.Blocks` is the low-level API: you place components yourself.
* `with gr.Row():` puts the input and output **side by side**. Without it, they
  stack vertically.
* `lookup_btn.click(fn=..., inputs=..., outputs=...)` is the event listener. When
  the button is clicked, Gradio reads `row_input`, calls `get_iris_row`, and writes
  the return value into `row_output`.
* Unlike `gr.Interface`, nothing is automatic: every component and every event is
  explicit. That is the price of full layout control.

## Challenge 3 — Mean of a selected Iris column

### Question
Create an app with a dropdown to choose an Iris column and a button that displays
the mean of that column.

### Solution

```python
numeric_columns = iris_df.select_dtypes(include="number").columns.tolist()

def calculate_mean(column_name):
    if column_name not in numeric_columns:
        return None
    return round(float(iris_df[column_name].mean()), 4)

with gr.Blocks(title="Iris Column Mean") as iris_stats:
    column_dropdown = gr.Dropdown(choices=numeric_columns,
                                  value="sepal_length", label="Column")
    mean_button = gr.Button("Calculate mean", variant="primary")
    mean_output = gr.Number(label="Mean value", precision=4)
    mean_button.click(fn=calculate_mean,
                      inputs=column_dropdown, outputs=mean_output)

iris_stats.launch()
```

### Explanation
* `select_dtypes(include="number")` keeps only the four measurement columns. If
  `species` were in the dropdown, `.mean()` would fail on strings.
* `gr.Dropdown` returns the selected **column name**, not the column data.
  `iris_df[column_name]` selects the column; `.mean()` computes the mean.
* `gr.Number` is the natural output for a single number.
* The `.click` event implements the “on demand” requirement. Adding
  `column_dropdown.change(...)` would also recompute immediately when the
  selection changes.

## Challenge 4 — Shopping cart with `gr.State`

### Question
Build a shopping cart with a product catalog, add-to-cart with quantities, cart
management (view/update/remove/clear), live total calculation, state persistence
across interactions, and edge-case handling.

### State design

```python
{
    "items": [
        {"product": "Apple", "price": 1.50, "quantity": 2},
        ...
    ],
    "total": 3.00,
}
```

`gr.State(empty_cart())` stores this dictionary invisibly. It is **per browser
session**: two users do not share a cart.

### Core handlers

```python
def add_to_cart(product, quantity, cart):
    cart = copy.deepcopy(cart)
    quantity = int(quantity)
    for item in cart["items"]:
        if item["product"] == product:
            item["quantity"] += quantity
            break
    else:
        cart["items"].append({"product": product,
                              "price": PRODUCTS[product],
                              "quantity": quantity})
    return finalize(cart, f"Added {quantity} × {product}.")
```

`finalize()` recomputes the total and returns the four values the UI expects:

```python
return cart, table, total, message
```

These map to the outputs:

```python
outputs = [cart_state, cart_table, total_output, status_output]
```

### Explanation
* **Why `copy.deepcopy`?** Gradio may keep a reference to the previous state.
  Mutating the dictionary in place can create aliasing bugs and may prevent Gradio
  from detecting a change. Deep-copying gives each handler a clean object.
* **Why return the table and total too?** Every operation (add, update, remove,
  clear) refreshes the table, total and status message in one event. The UI never
  goes out of sync.
* **Duplicate additions** increase the existing line's quantity instead of adding
  a second identical row.
* **Edge cases handled:** quantity ≤ 0 or non-numeric, unknown product,
  updating/removing an item that is not in the cart, clearing an empty cart.
* **`gr.Dataframe(interactive=False)`** is used for read-only tables.
* The lecture demo uses `cart.change(...)`; the solved version returns the outputs
  directly from each event. Both patterns work; the explicit version is easier to
  follow for a larger cart UI.

## Challenge 5 — A memoryful chatbot

### Question
Extend the chatbot so the bot tells the user how many messages are in the
conversation history.

### Solution

```python
def user_turn(user_message, history):
    history = history or []
    if not user_message or not user_message.strip():
        return "", history
    return "", history + [{"role": "user", "content": user_message}]

def bot_turn(history):
    history = history or []
    user_messages = [m["content"] for m in history if m["role"] == "user"]
    total_messages = len(history)          # includes the latest user message
    last_user_message = user_messages[-1] if user_messages else ""

    time.sleep(1)  # simulate model latency

    reply = (
        f"You said: **{last_user_message}**\n\n"
        f"📊 The conversation history currently contains **{total_messages}** "
        f"message(s), including **{len(user_messages)}** from you. "
        f"With this reply it becomes **{total_messages + 1}**."
    )
    return history + [{"role": "assistant", "content": reply}]

with gr.Blocks() as memory_chatbot:
    chatbot = gr.Chatbot(label="Conversation")
    msg = gr.Textbox(label="Your Message")
    clear = gr.ClearButton([msg, chatbot])
    msg.submit(user_turn, [msg, chatbot], [msg, chatbot], queue=False).then(
        bot_turn, chatbot, chatbot
    )

memory_chatbot.launch()
```

### Explanation
* **Messages format.** Gradio 5/6 stores history as a list of dictionaries:
  `{"role": "user"|"assistant", "content": "..."}`. The old tuple format is
  deprecated.
* **Event chain.** `msg.submit(...)` first calls `user_turn`, which clears the
  textbox and appends the user message. `.then(...)` waits for that to finish and
  calls `bot_turn` with the updated history.
* **Counting.** At the start of `bot_turn`, the history already includes the
  latest user message:
  * `len(history)` = total messages so far (user + assistant),
  * `sum(role == "user")` = number of user turns,
  * after appending the bot reply, the total becomes `len(history) + 1`.
* **Where is the memory?** The `gr.Chatbot` component itself stores the history;
  Gradio passes it in and writes the returned list back. A separate `gr.State([])`
  is an alternative when other components also need the history.
* `queue=False` lets the user message appear immediately; the bot reply follows.
* `gr.ClearButton([msg, chatbot])` resets the textbox and the conversation.

## Challenge 6 — Live Iris plot with a slider

### Question
Create a `gr.Blocks` app with a slider for the minimum sepal length and a
`gr.Plot`; the slider's `.change` event filters the Iris DataFrame and returns a
Plotly Express scatter plot.

### Solution

```python
def filter_iris_plot(min_sepal_length):
    filtered = iris_df[iris_df["sepal_length"] >= min_sepal_length]
    if filtered.empty:
        return px.scatter(title="No flowers with that sepal length")
    return px.scatter(
        filtered, x="sepal_length", y="sepal_width",
        color="species", symbol="species",
        size="petal_length", size_max=18,
        hover_data=["petal_length", "petal_width"],
    )

with gr.Blocks() as live_iris:
    slider = gr.Slider(
        minimum=float(iris_df["sepal_length"].min()),
        maximum=float(iris_df["sepal_length"].max()),
        value=5.0, step=0.1,
        label="Minimum sepal length (cm)",
    )
    plot = gr.Plot(value=filter_iris_plot(5.0))
    slider.change(fn=filter_iris_plot, inputs=slider, outputs=plot)

live_iris.launch()
```

### Explanation
* The slider bounds come from the actual data (`min()`/`max()`), so the user
  cannot select impossible values.
* `filter_iris_plot` filters with a boolean mask and handles the empty case.
* `gr.Plot(value=filter_iris_plot(5.0))` renders an initial chart before any
  interaction. Without `value`, the panel is empty at startup.
* `slider.change(...)` re-runs the function when the value is committed (usually
  on mouse release). `.input` would fire continuously while dragging; it is
  smoother but more expensive. The challenge asks for `.change`.
* `color` distinguishes species; `symbol` adds a second visual cue (colour-blind
  friendly); `size` encodes petal length; `hover_data` shows the rest.

## Challenge 9 — Multi-filter image processor

> The provided notebook jumps from Challenge 6 to Challenge 9; there are no
> Challenge 7/8 cells.

### Question
Build an image app with a Pillow input, a `gr.CheckboxGroup` for multiple filters,
a Pillow output, a function that applies selected filters in sequence, and the
checkbox group's `.change` event.

### Solution outline

```python
def grayscale(image):
    return ImageOps.grayscale(_rgb(image)).convert("RGB")

def sepia(image):
    matrix = (0.393, 0.769, 0.189, 0.0,
              0.349, 0.686, 0.168, 0.0,
              0.272, 0.534, 0.131, 0.0)
    return _rgb(image).convert("RGB", matrix)

def blur(image):
    return _rgb(image).filter(ImageFilter.GaussianBlur(radius=2))

def sharpen(image):
    return _rgb(image).filter(ImageFilter.SHARPEN)

def edge_enhance(image):
    return _rgb(image).filter(ImageFilter.EDGE_ENHANCE_MORE)

def emboss(image):
    return _rgb(image).filter(ImageFilter.EMBOSS)

def invert(image):
    return ImageOps.invert(_rgb(image))

FILTER_FUNCTIONS = {
    "Grayscale": grayscale, "Sepia": sepia, "Blur": blur,
    "Sharpen": sharpen, "Edge Enhance": edge_enhance,
    "Emboss": emboss, "Invert": invert,
}

def apply_filters(image, filter_choices):
    if image is None:
        return None
    result = image.convert("RGB")
    for name in FILTER_CHOICES:          # canonical order
        if name in filter_choices and name in FILTER_FUNCTIONS:
            result = FILTER_FUNCTIONS[name](result)
    return result
```

### Explanation
* **Pure filter functions.** Each filter takes a `PIL.Image` and returns a
  `PIL.Image`, so they can be composed.
* **Order matters.** Checkbox groups return values in the order the choices were
  defined, not the order the user clicked. The code applies filters in a fixed
  canonical order, making the result reproducible. Example: Grayscale → Sepia
  gives a tinted greyscale image; Sepia → Grayscale removes the tint.
* **Why convert to RGB?** `ImageOps.grayscale` returns mode `"L"`;
  `ImageOps.invert` does not accept every mode. Converting back to RGB after each
  filter keeps the pipeline composable.
* `gr.Image(type="pil")` hands the function a Pillow image. `interactive=False`
  makes the output read-only.
* `filter_choices.change(...)` updates the output when the selection changes; the
  **Apply filters** button provides an explicit trigger.
* `gr.ClearButton([input_image, output_image])` resets both panels.
* If no image is uploaded, `apply_filters` returns `None`; Gradio shows an empty
  output instead of raising.

---

# Part 3 — Other Gradio notes

## The first demo bug
The original notebook contains

```python
demo.launch)
```

which is a syntax error (a closing parenthesis instead of a call). The solved
notebook uses `demo.launch()`.

## The old chatbot API
The original chatbot demo uses tuple history:

```python
history = [[user_message, bot_message], ...]
```

Gradio 5/6 use messages:

```python
history = [{"role": "user", "content": ...},
           {"role": "assistant", "content": ...}]
```

The solved notebook modernises both the demo and Challenge 5.

## Optional transformers demo
The sentiment-analysis demo downloads a Hugging Face model and needs

```bash
pip install transformers torch
```

It is optional for the challenges; the solved notebook includes a note telling
you to skip that cell if the packages are not installed.

## Iris loader fallback
The original loader reads the UCI URL. If the network is unavailable, the solved
version falls back to `sklearn.datasets.load_iris`, so the challenges still work
offline.

---

# Part 4 — Quick run commands

## Streamlit

```bash
cd StreamLit/SEDS_Lab_StreamLit
pip install -r requirements.txt
streamlit run app.py
```

## Gradio

```bash
cd Gradio/SEDS_Lab_Gradio
pip install --upgrade gradio pandas numpy pillow plotly scikit-learn
jupyter notebook SEDS_Lab_GR_SOLVED.ipynb
```

Optional for the sentiment demo:

```bash
pip install transformers torch
```

---

# Part 5 — Summary table

| Lab | Challenge / requirement | Solution |
|---|---|---|
| Streamlit | Dynamic live data | `yfinance` + `@st.cache_data(ttl=3600)` |
| Streamlit | Custom date range | `st.sidebar.date_input` + in-memory filter |
| Streamlit | Retrieval errors | `try/except` + bundled CSV fallback |
| Streamlit | Preprocessing | `_standardise()` (MultiIndex, numeric, duplicates, derived columns) |
| Streamlit | Descriptive statistics | `describe`, skew, kurtosis, missing, KPI cards |
| Streamlit | Price trends | Plotly candlestick/line/area + moving averages + volume |
| Streamlit | Advanced stats | distribution, correlation heatmap, seasonality, rolling volatility |
| Streamlit | ML model | lag/MA/volume features → next-day close; chronological split |
| Streamlit | Tabs / options | `st.tabs`, radio, selectbox, sidebar |
| Gradio 1 | Iris row lookup | `gr.Interface` + `gr.Number` + `gr.JSON`, int cast, bounds check |
| Gradio 2 | Blocks recreation | `gr.Blocks` + `gr.Row` + button `.click` |
| Gradio 3 | Column mean | numeric dropdown + button + `gr.Number` |
| Gradio 4 | Shopping cart | `gr.State` dict + add/update/remove/clear + live total |
| Gradio 5 | Memoryful chatbot | messages history + `.submit().then()` + message counting |
| Gradio 6 | Live Iris plot | slider `.change` + filtered Plotly scatter |
| Gradio 9 | Image filters | Pillow filter functions + `CheckboxGroup` + composition |

---

*Educational material for SEDS Lab 7. The Streamlit forecast is a teaching
baseline, not financial advice.*
