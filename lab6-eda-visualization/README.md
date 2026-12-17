# Lab 6 — Data Preparation, Automated EDA & Interactive Visualisation

**Module:** SEDS (Software Engineering for Data Science) · ESI Sidi Bel Abbès

## Overview

Four modules of foundational preparation/EDA tutorials followed by five
comprehensive challenges, executed end-to-end in a reproducible notebook.

## What was covered

- **Module 1 — Data preparation & automated EDA** — `missingno` matrix and
  dendrogram on iTunes data; Challenge 1: Titanic missing-data analysis
  (missingness patterns by passenger class, imputation/drop recommendations);
  Challenge 2: automated profiling with `ydata-profiling`.
- **Module 2 — Distributions & relationships** — interactive violin plots with
  year dropdown, scatter plots and hover correlation heatmap, box plot + slider.
- **Module 3 — Interactive/hierarchical charts** — animated histograms with
  slider + bin controls, sunburst and treemap charts.
- **Module 4 — Faceting & geospatial storytelling** — faceted scatter plots,
  choropleth map with projection dropdown.
- **Challenges 3–5** — Google Play Store 2D density/relationship analysis,
  animated renewable-energy choropleth, hierarchical renewable-energy charts.

The solved notebook was executed from top to bottom with no errors and all
outputs saved. Key findings and a file index are documented in
[`SOLUTION_GUIDE.md`](SOLUTION_GUIDE.md).

## Files

| Path | Description |
|---|---|
| `SEDS_LAB_6_SOLVED.ipynb` | Fully executed solved notebook (tutorials + all challenges) |
| `SEDS_LAB_6_SOLVED.html` | Standalone HTML export for reading without Jupyter |
| `SEDS_LAB_6.ipynb` | Original untouched lab notebook |
| `SOLUTION_GUIDE.md` | What was done, results at a glance and how to run |
| `requirements.txt` | Python dependencies |
| `data/itunes_data.csv` | Original iTunes dataset |
| `data/external/README.md` | Sources of the three external challenge datasets (auto-downloaded by `ensure_dataset()` on first run) |
| `reports/itunes_profile.html`, `reports/titanic_profile.html` | Saved `ydata-profiling` reports |
| `figures/`, `SEDS_Lecture_06.pdf` | Logo and lecture slides |

> The three large external CSV files (athlete events ~41 MB, Google Play
> Store, share of renewables) are not committed; the notebook downloads them
> once into `data/external/` when run.

## How to run

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
jupyter lab SEDS_LAB_6_SOLVED.ipynb   # Kernel > Restart & Run All
```

## Skills

- Missing-data diagnostics and automated EDA/profiling
- Interactive Plotly visualisation design (multiple chart families)
- Geospatial and hierarchical data storytelling
- Reproducible notebook engineering (portable paths, cached downloads)
