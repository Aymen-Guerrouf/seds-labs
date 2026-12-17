# SEDS Lab 7 — Streamlit & Gradio

Two solved labs from the SEDS 2026 course (Web Development for Data Science):

1. **Streamlit** — a Bitcoin (BTC-USD) analytics dashboard.
2. **Gradio** — six challenge solutions plus a multi-filter image app.

## Quick start

### Streamlit dashboard

```bash
cd StreamLit/SEDS_Lab_StreamLit
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Open <http://localhost:8501>. The app downloads live `BTC-USD` data from Yahoo
Finance and falls back to the bundled historical CSV if the network is unavailable.

### Gradio notebook

```bash
cd Gradio/SEDS_Lab_Gradio
pip install --upgrade gradio pandas numpy pillow plotly scikit-learn
jupyter notebook SEDS_Lab_GR_SOLVED.ipynb
```

Run the cells from top to bottom. The optional sentiment demo needs
`pip install transformers torch`; you can skip it without affecting the challenges.

## Contents

| Path | Description |
|---|---|
| `SOLUTIONS.md` | **Detailed question-by-question explanations for both labs** |
| `DEPLOYMENT.md` | **Push to GitHub and deploy both apps live** |
| `StreamLit/SEDS_Lab_StreamLit/app.py` | Complete Streamlit dashboard |
| `StreamLit/SEDS_Lab_StreamLit/SEDS_Lab_SL_SOLVED.ipynb` | Solved Streamlit notebook + walkthrough |
| `StreamLit/SEDS_Lab_StreamLit/README.md` | Streamlit-specific documentation |
| `StreamLit/SEDS_Lab_StreamLit/data/cleaned_bitcoin_price.csv` | Offline BTC snapshot (Lab 4 output) |
| `Gradio/SEDS_Lab_Gradio/SEDS_Lab_GR.ipynb` | Original Gradio lab |
| `Gradio/SEDS_Lab_Gradio/SEDS_Lab_GR_SOLVED.ipynb` | Every Gradio challenge solved + explanations |
| `Gradio/SEDS_Lab_Gradio/README.md` | Gradio-specific documentation |
| `Gradio/SEDS_Lab_Gradio/requirements.txt` | Gradio dependencies |

## What is covered

### Streamlit

* live data loading with caching, custom date range and offline fallback;
* data cleaning and feature derivation;
* KPI cards, descriptive statistics, correlation, seasonality, rolling volatility;
* interactive Plotly candlestick/line/area charts with moving averages and volume;
* Linear Regression / Random Forest next-day forecast with chronological split,
  metrics, residual plot, feature importance and confidence interval;
* tabbed UI, sidebar controls, error handling and CSV export.

### Gradio

| Challenge | Topic |
|---|---|
| 1 | Iris row lookup with `gr.Interface` |
| 2 | Same app rebuilt with `gr.Blocks` and `gr.Row` |
| 3 | Column mean with a dropdown and a button |
| 4 | Shopping cart with `gr.State` (add/update/remove/clear, live total) |
| 5 | Memoryful chatbot with message counting |
| 6 | Live Plotly Iris scatter filtered by a slider |
| 9 | Multi-filter image processor with Pillow |

> The Gradio lab has no Challenge 7/8; the numbering follows the original file.

## Deploy live

See **[DEPLOYMENT.md](DEPLOYMENT.md)** for the full walkthrough. In short:

* **Streamlit** → [Streamlit Community Cloud](https://share.streamlit.io), main file
  `StreamLit/SEDS_Lab_StreamLit/app.py`.
* **Gradio** → [Hugging Face Spaces](https://huggingface.co/new-space) with the
  contents of `Gradio/SEDS_Lab_Gradio/`; `app.py` is the single entrypoint.
* **GitHub Pages cannot run Python** — it only serves static files.

The repository includes a root `requirements.txt`, a deployable
`Gradio/SEDS_Lab_Gradio/app.py`, and a `.gitignore` for this purpose.
