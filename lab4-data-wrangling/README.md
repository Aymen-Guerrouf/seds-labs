# Lab 4 — Data Processing & Cleaning: Ingestion and Wrangling with Pandas

**Module:** SEDS (Software Engineering for Data Science) · ESI Sidi Bel Abbès

## Overview

Hands-on data ingestion, exploratory analysis and cleaning across four
challenges using `pandas`, SQL and multiple file formats.

## Challenges solved

| Challenge | Dataset | Key points |
|---|---|---|
| 1 — SQL analysis | `chinook.db` (SQLite) | Joined `genres` and `tracks` on `GenreId`, `GROUP BY` genre and `AVG(Milliseconds)` to find the genres with the longest average songs |
| 2 — iTunes data | CSV + Excel + SQLite (3 sources) | Ingested the same schema from `pd.read_csv`, `pd.read_excel` and `pd.read_sql_query`; profiled and cleaned the data; executive summary and export to Excel |
| 3 — Oil & Gas cleaning | `oil_gas_data.csv` | Handled `;` separator, `latin-1` encoding, numbers stored as text with units, and `dd/mm/yyyy` dates; cleaned and saved the dataset |
| 4 — Bitcoin prices | Local JSON + Yahoo Finance CSV | Ingested both sources, standardised columns, concatenated, ran EDA and a cleaning checklist, and exported `cleaned_bitcoin_price.csv` (+ Excel) |

## Files

| Path | Description |
|---|---|
| `SEDS_Lab4_SOLVED.ipynb` | Solved notebook with all solutions, explanations and outputs |
| `SEDS_Lab4_SOLVED.html` | Rendered HTML export of the solved notebook |
| `SEDS_Lab4.ipynb` | Original lab notebook with the challenge statements |
| `data/` | Raw datasets (`chinook.db`, CSV/XLSX/JSON) and cleaned outputs |
| `figures/` | Lecture diagrams and logo |
| `SEDS_Lecture_04.pdf` | Lecture 4 slides |

## How to run

```bash
pip install jupyter pandas numpy openpyxl matplotlib seaborn yfinance
jupyter notebook SEDS_Lab4_SOLVED.ipynb   # run from this folder
```

Challenge 4 live download needs internet access; a saved cleaned BTC dataset
lives in `data/cleaned_bitcoin_price.csv`.

## Skills

- Multi-format data ingestion (CSV, Excel, SQLite, JSON, web download)
- SQL joins/aggregations from Python
- Data-quality diagnosis and cleaning pipelines
- Exporting ready-to-use datasets
