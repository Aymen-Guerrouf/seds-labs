# Software Engineering for Data Science (SEDS) — Lab Portfolio

Completed lab work from the **Practical Training Series on Software Engineering
for Data Science (SEDS)** at **ESI Sidi Bel Abbès**, by **Aymen Guerrouf**.

Each lab folder contains the original notebook, the solved notebook (and/or an
HTML export for easy reading), the lecture slides, and the data or supporting
files needed to reproduce the work.

---

## Labs at a glance

| # | Lab | Topics & skills | Solved deliverables |
|---|---|---|---|
| 1 | [Introduction to Data Science](lab1-intro-to-data-science/) | Data science concepts, interactive quiz with `ipywidgets` | `SEDS_Lab1.ipynb`, `quiz.py` |
| 2 | [Python & Jupyter Basics](lab2-python-jupyter/) | Variables, operators, strings, lists, dicts, `math`, matrices, Jupyter slides | `SEDS_Lab2_SOLVED.ipynb`, slides HTML |
| 3 | [Modularity, Readability & Refactoring](lab3-modularity-refactoring/) | OOP, inheritance, modules, packages (`setup.py`), PEP 8, refactoring | `SEDS_Lab3_SOLVED.ipynb`, `simple_linreg` + `rocket` packages |
| 4 | [Data Wrangling with Pandas](lab4-data-wrangling/) | CSV/Excel/SQLite/JSON ingestion, EDA, cleaning, export (Chinook, iTunes, Oil & Gas, Bitcoin) | `SEDS_Lab4_SOLVED.ipynb`, `SEDS_Lab4_SOLVED.html` |
| 5 | [Documents & Web Scraping](lab5-web-scraping/) | Text processing (NLTK), BeautifulSoup, Selenium, APIs/JSON | `SEDS_Lab5_SOLVED.ipynb`, `TP5_Explanation.md/.pdf` |
| 6 | [Data Prep & Interactive EDA](lab6-eda-visualization/) | `missingno`, `ydata-profiling`, Plotly charts, maps, animations, challenges | Executed notebook + HTML, `SOLUTION_GUIDE.md`, profiling reports |
| 7 | [Streamlit & Gradio](lab7-streamlit-gradio/) | Full Streamlit BTC dashboard, ML forecasting, Gradio components/state/chatbot/image filters | `app.py`, solved notebooks, `SOLUTIONS.md` |
| — | [MLOps with W&B](mlops-wandb/) | Experiment tracking, artifacts, sweeps, model registry, monitoring, retraining | `SEDS_LAB_MLOPS_SOLVED.ipynb`, `SOLUTION_GUIDE.md` |

---

## Skills demonstrated

- **Python engineering** — writing clean OOP code, building installable
  packages with `setup.py`, refactoring, and following PEP 8 conventions.
- **Data wrangling** — reading heterogeneous sources (CSV, Excel, SQLite, JSON,
  web APIs), diagnosing data-quality issues, cleaning and exporting datasets
  with pandas.
- **Web scraping & text processing** — static scraping with `requests` +
  BeautifulSoup, dynamic browser automation with Selenium and explicit waits,
  tokenisation and frequency analysis with NLTK, document parsing with
  `python-docx`.
- **EDA & visualisation** — profiling reports, missing-data analysis,
  interactive Plotly visualisations (scatter, violin, heatmap, sunburst,
  treemap, choropleth, animations) and dashboard storytelling.
- **Data apps** — building and structuring a complete Streamlit analytics app
  with caching, ML forecasting, Plotly charts and error handling; building
  Gradio interfaces with Blocks, events, state, live plots and image processing.
- **MLOps** — tracking runs with Weights & Biases, versioning datasets and
  models as artifacts, hyperparameter sweeps, model registry, monitoring and
  automated retraining across the full lifecycle.

---

## Repository layout

```text
seds-labs/
├── lab1-intro-to-data-science/
├── lab2-python-jupyter/
├── lab3-modularity-refactoring/
│   └── packages/           # simple_linreg and rocket packages
├── lab4-data-wrangling/
├── lab5-web-scraping/
├── lab6-eda-visualization/
├── lab7-streamlit-gradio/
│   ├── StreamLit/SEDS_Lab_StreamLit/
│   └── Gradio/SEDS_Lab_Gradio/
└── mlops-wandb/
```

Every lab has its own `README.md` with objectives, what was solved and how to
run it.

---

## How to view and run

- **Solved notebooks** (`*_SOLVED.ipynb` / `*_Solved.ipynb`) are the main
  deliverables; GitHub renders the notebooks, including outputs, directly.
- **HTML exports** (`*.html`) can be downloaded and opened in a browser for an
  offline read-only version.
- To re-run a notebook: open its lab folder, install the dependencies (each lab
  `README.md` lists them, or use the provided `requirements.txt`), and launch
  Jupyter/Colab from that folder so relative paths such as `figures/` and
  `data/` resolve.
- Two apps are directly runnable:
  - **Streamlit:** `cd lab7-streamlit-gradio/StreamLit/SEDS_Lab_StreamLit && streamlit run app.py`
  - **Gradio:** `cd lab7-streamlit-gradio/Gradio/SEDS_Lab_Gradio && python app.py`

---

## Notes

- This folder is a clean curated copy: virtualenvs, `.ipynb_checkpoints`,
  `__pycache__`, caches, nested `.git` directories and very large generated
  model binaries were excluded.
- `lab6-eda-visualization` includes the original iTunes dataset and profiling
  reports; the three large external challenge datasets are downloaded
  automatically by `ensure_dataset()` on first run (see `data/external/README.md`).
- `mlops-wandb` requires a personal Weights & Biases account/API key; replace
  the `ENTITY` value as described in its `README.md` and `SOLUTION_GUIDE.md`.
- `lab7-streamlit-gradio` uses live Yahoo Finance data when available and falls
  back to the bundled BTC snapshot offline.
