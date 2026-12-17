---
title: SEDS Lab 7 Gradio Challenges
emoji: 🚀
colorFrom: indigo
colorTo: pink
sdk: gradio
app_file: app.py
pinned: false
---

# Gradio Lab — Solved Notebook + deployment app

This folder contains the solved version of the Gradio lab and a single-file
Gradio application for live deployment.

## Files

| File | Purpose |
|---|---|
| `SEDS_Lab_GR.ipynb` | Original lab notebook |
| `SEDS_Lab_GR_SOLVED.ipynb` | Solved notebook (all challenges + explanations) |
| `app.py` | All challenges combined into one deployable Gradio app |
| `requirements.txt` | Python dependencies |

## Run it

```bash
cd Gradio/SEDS_Lab_Gradio
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
jupyter notebook SEDS_Lab_GR_SOLVED.ipynb
```

Run the cells from top to bottom. The optional transformer sentiment demo needs
`pip install transformers torch`; it is clearly marked and can be skipped.

## Challenges solved

| # | Challenge | Key idea |
|---|---|---|
| 1 | Iris row lookup | `gr.Interface`, `gr.Number`, `gr.JSON`, `iloc`, bounds check |
| 2 | Rebuild with Blocks | `gr.Blocks`, `gr.Row`, button `.click` |
| 3 | Column mean | numeric `gr.Dropdown`, button, `gr.Number` |
| 4 | Shopping cart | `gr.State` dict, add/update/remove/clear, live total |
| 5 | Memoryful chatbot | messages history, `.submit().then()`, message counting |
| 6 | Live Iris plot | slider `.change` + filtered Plotly scatter |
| 9 | Image processor | Pillow filters, `CheckboxGroup`, filter composition |

> The lab jumps from Challenge 6 to Challenge 9; there are no Challenge 7/8 cells.

## Compatibility notes

* The solutions target **Gradio 5/6**. In these versions `gr.Chatbot` uses the
  messages format (`{"role": ..., "content": ...}`), not the old tuple format.
* The first demo in the original notebook had a syntax error
  (`demo.launch)`); the solved version uses `demo.launch()`.
* The Iris loader falls back to `sklearn.datasets.load_iris` if the UCI URL is
  unreachable, so the challenges work offline.
* `gr.Number` values are cast to `int` before positional indexing, because Gradio
  can send floats.

## ZeroGPU hosting (free Hugging Face accounts)

In 2026, free Hugging Face accounts can only host **Gradio** Spaces on **ZeroGPU**
(`cpu-basic` requires a paid plan). ZeroGPU refuses to start a Space that has no
function decorated with `@spaces.GPU`, which is why the logs show:

```text
No @spaces.GPU function detected during startup
```

`app.py` therefore declares one no-op placeholder:

```python
try:
    import spaces

    @spaces.GPU
    def _zerogpu_startup_placeholder():
        return None

except ImportError:
    pass
```

* It satisfies the ZeroGPU startup check.
* It is **never called**, so no GPU quota is consumed and the app stays on CPU.
* `spaces` is provided by the Hugging Face Spaces runtime; do **not** add it to
  `requirements.txt` (the local import is optional).

No other change is needed: the application is CPU-only and runs normally on
ZeroGPU hardware.

See `../SOLUTIONS.md` at the repository root for the full explanations.
