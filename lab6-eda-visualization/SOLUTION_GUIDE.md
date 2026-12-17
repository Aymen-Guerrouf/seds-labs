# SEDS Lab 6 — Solution guide

## What was generated

| File | Purpose |
|---|---|
| `SEDS_LAB_6_SOLVED.ipynb` | Fully executed notebook: all tutorials + all five challenges solved in place. |
| `SEDS_LAB_6_SOLVED.html` | Standalone HTML export for reading without Jupyter. |
| `requirements.txt` | Python dependencies for reproducing the notebook. |
| `reports/itunes_profile.html` | `ydata-profiling` report for the iTunes dataset. |
| `reports/titanic_profile.html` | `ydata-profiling` report for the Titanic dataset. |
| `data/external/*.csv` | Cached copies of the three external challenge datasets. |
| `SEDS_LAB_6.ipynb` | Original lab, left untouched. |

The notebook was executed from top to bottom with no errors. All Plotly
figures are interactive in JupyterLab / VS Code, and the HTML export keeps
them interactive as well.

## How to run it

```bash
cd SEDS_Lab_06_2026
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

jupyter lab SEDS_LAB_6_SOLVED.ipynb
```

Run **Kernel → Restart & Run All**. The first cell defines:

* `DATA_DIR`, `EXTERNAL_DIR`, `REPORTS_DIR` (via `pathlib`);
* `ensure_dataset(filename)`, which downloads a challenge dataset **once**
  into `data/external/` and reuses the cached file afterwards;
* the Plotly renderer `plotly_mimetype+notebook_connected`.

The notebook is therefore independent of Colab's `/content/...` paths and can
run offline after the first download.

## How the solution is organised

1. **Setup & reproducibility** — imports, paths, cached dataset loader,
   Plotly rendering.
2. **Module 1** — `missingno` matrix/dendrogram on iTunes, then Challenge 1
   (Titanic missingness) and Challenge 2 (automated EDA).
3. **Module 2** — box plot + year slider, violin plot + year dropdown, animated
   scatter, correlation heatmap.
4. **Module 3** — animated histogram with **both** a year slider and a bin
   slider, sunburst, treemap.
5. **Module 4** — faceted scatter, choropleth with projection dropdown.
6. **Challenges** — Olympic violin/outliers, Play Store 2D density,
   animated renewable-energy choropleth, hierarchical renewable-energy charts.

## Challenge results at a glance

### Challenge 1 — Titanic missingness

* `deck` 688/891 = **77.2 %** missing, `age` 177/891 = **19.9 %**,
  `embarked` / `embark_town` 2/891 = **0.2 %**.
* Missingness is **systematic**: `deck` is missing for 97.6 % of 3rd-class
  vs 19.0 % of 1st-class passengers; `age` is missing for 27.7 % of 3rd class
  vs 6.0 % of 2nd class.
* Recommended: keep `deck` as `"Unknown"`, impute `age` with a class/sex-aware
  model, and drop/impute the two `embarked` rows.

### Challenge 2 — Automated EDA

Three data-quality issues:

1. high missingness (`deck` 77.2 %, `age` 19.9 %);
2. 107 exact duplicate rows (12.0 %);
3. skewed `fare` (median 14.45, max 512.33, 15 zero fares) plus 177 missing
   ages. Redundant encodings (`survived`/`alive`, `pclass`/`class`,
   `embarked`/`embark_town`, `sex`/`who`/`adult_male`) are a fourth
   structural issue.

Interesting Spearman correlations:

* `fare` vs `pclass` **−0.69**;
* `adult_male` vs `survived` **−0.56**;
* `sibsp` vs `parch` **+0.45**.

The full report is saved to `reports/titanic_profile.html`.

### Challenge 3 — Olympic heights

* 271,116 athlete-event rows; **31,072** medal winners with recorded height.
* Median height: **181 cm male**, **170 cm female**.
* Gold/Silver/Bronze distributions are almost identical within each gender;
  medal type is not associated with height.
* Tukey's 1.5 × IQR rule flags **245 female** and **269 male** outliers.
  The tallest values (210 cm female, 223 cm male) belong to basketball /
  volleyball players, so they are genuine and were kept.

### Challenge 3 (second) — Play Store 2D density

* 10,841 raw apps; 1,474 missing ratings, 1 invalid rating (> 5), 1,696
  missing/unparseable sizes; **7,729** apps used in the density map.
* Densest region: **Rating 4.0–4.6**, **Size 2–20 MB**.
* Pearson **r = 0.084** (r² = 0.007), Spearman **r = 0.069**: essentially no
  relationship between size and rating.

### Challenge 4 — Renewable electricity choropleth

* 4,866 country-year observations, 213 countries, **2000–2022**.
* Regional aggregates (`World`, `Africa`, `OECD`, …) are removed by keeping
  only ISO-3 codes.
* Colour range is fixed at **0–100 %** across all animation frames, so colour
  is comparable over time.
* Use the play button or year slider to animate; hover shows country and
  share.

### Challenge 5 — Renewable-energy hierarchy

* Continent is resolved from the **ISO-3 code first**, with a
  `pycountry_convert` name fallback and an alias table for OWID spellings.
* The latest year in the dataset is selected dynamically (**2022** in this
  snapshot); **198** countries are plotted after removing aggregates and
  zero/non-positive shares.
* Sunburst: best for comparing the **continent arcs** at the top level.
* Treemap: best for comparing **individual country rectangles** and labels.
* Caveat: `Renewables` is a **percentage**, so parent areas are sums of
  country shares, not TWh. For absolute production, multiply the share by
  total electricity generation before using it as `values`.

## Tutorial bugs fixed

| Original issue | Fix |
|---|---|
| `/content/sample_data/itunes_data.csv` (Colab-only path) | Uses `DATA_DIR / "itunes_data.csv"` via `pathlib`. |
| Box-plot year slider passed one Series instead of one array per trace | Data arrays are built in `fig.data` trace order. |
| Violin dropdown rebuilt `x` as a single Series and mismatched trace order | Same trace-order fix; valid `x`/`y` arrays for every year. |
| Bin slider replaced the year-animation slider created by `px.histogram` | Both sliders are kept; `nbinsx` is removed from frames so the bin control survives animation. |
| Mixed renderers / Colab assumptions | Dual Plotly renderer and cached local data. |

## Data sources and notes

* iTunes: local `data/itunes_data.csv` (3,503 rows).
* Titanic: `seaborn.load_dataset("titanic")` (891 rows).
* Olympic history: public GitHub mirror of the Kaggle
  `heesoo37/120-years-of-olympic-history-athletes-and-results` dataset
  (271,116 rows).
* Google Play Store: public GitHub mirror of the Kaggle
  `lava18/google-play-store-apps` dataset (10,841 rows).
* Renewable electricity share: Our World in Data
  `share-electricity-renewables.csv` (7,615 rows, 1900–2025).

The notebook downloads the external files only if they are missing, so the
cached copies in `data/external/` make the run deterministic.
