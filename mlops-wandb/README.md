# MLOps in Practice with Weights & Biases (W&B)

**Module:** SEDS — Software Engineering for Data Science (Part 4: MLOps) · ESI Sidi Bel Abbès

## Overview

Hands-on MLOps lab covering the complete lifecycle of a machine-learning
project with Weights & Biases: experiment tracking, dataset/model versioning,
hyperparameter optimization, model registry, monitoring and automated
retraining.

## What was solved

### Part 1 — Experiment tracking

- Initialised W&B runs and logged simulated training metrics (`acc`, `loss`).
- **Challenge 1** — extended the training loop to log:
  - decaying learning rate (`lr0 * 0.95 ** epoch`),
  - validation accuracy and validation loss,
  - simulated CPU/GPU usage,
  - generalization gap (`acc - val_acc`),
  all on a shared epoch axis, with notes on how to read the charts.

### Part 2 — Full MLOps lifecycle (California Housing)

- Phase 1: data ingestion/preparation and versioning as a W&B **dataset artifact**.
- Phases 2–3: Random Forest **sweep** for hyperparameter optimization.
- Phase 4: registering the model in the W&B **model registry**.
- Phase 5: monitoring and maintenance.
- Phase 6: automated retraining and updates.

### Challenge 2 — Own scenario (Breast Cancer Wisconsin)

- Selected a new dataset/model combination: Logistic Regression on the built-in
  Breast Cancer dataset, main metric **F1-score** (plus accuracy, log-loss).
- Ran the full lifecycle: data prep → dataset artifact → sweep →
  best-run selection → model artifact/registry → monitoring → retraining.
- Full question-by-question explanation is in [`SOLUTION_GUIDE.md`](SOLUTION_GUIDE.md).

## Files

| Path | Description |
|---|---|
| `SEDS_LAB_MLOPS_SOLVED.ipynb` | Solved notebook: original tutorial + Challenge 1 + Challenge 2 with explanations |
| `SEDS_LAB_MLOPS.ipynb` | Original lab notebook, unchanged |
| `SOLUTION_GUIDE.md` | Detailed solution guide: what each challenge asked, what was done, how to run and interpret results |
| `SEDS_Lecture_MLOPs.pdf` | Lecture slides |
| `Figures/` | Diagrams referenced by the notebook |
| `breast_cancer_prepared/`, `breast_cancer_prepared_updated/`, `california_housing_prepared/` | Prepared train/test splits used by the pipelines |
| `best_breast_cancer_model.pkl`, `best_config.json`, `sweep_id.txt` | Small saved outputs from the sweep/registry runs |

> The notebook also saves a ~100 MB Random Forest model and `wandb/` run logs;
> those large generated binaries were removed from this curated copy. They are
> regenerated when the notebook is re-run.

## How to run

1. Open `SEDS_LAB_MLOPS_SOLVED.ipynb` in Jupyter or Google Colab.
2. Install and log in to W&B:
   ```python
   !pip install wandb scikit-learn pandas -q
   import wandb
   wandb.login()
   ```
3. Replace the `ENTITY` value in the notebook cells
   (`tyamo640-ecole-superieure-en-informatique`) with your own W&B username/team,
   or set the `WANDB_ENTITY` environment variable.
4. Run the cells in order. Challenge 2 uses a built-in scikit-learn dataset, so
   it does not depend on Colab sample files.

## Skills

- Experiment tracking and metric design with W&B
- Dataset and model artifacts/versioning
- Hyperparameter sweeps and best-run selection
- Model registry, monitoring, and automated retraining workflows
