# SEDS MLOps Lab — Solution Guide

## Files

| File | Purpose |
|---|---|
| `SEDS_LAB_MLOPS_SOLVED.ipynb` | The original lab notebook with **Challenge 1** and **Challenge 2** fully solved and explained. |
| `SEDS_LAB_MLOPS.ipynb` | The original notebook, unchanged. |
| `SOLUTION_GUIDE.md` | This guide: what was done, how to run it, and what every part means. |

> The virtual environment, `wandb/` run logs, checkpoints and the large
> generated model files (~100 MB `.pkl`) were removed from this repository
> copy to keep it lightweight. Re-running the solved notebook regenerates them.

---

## How to run the solved notebook

1. Open `SEDS_LAB_MLOPS_SOLVED.ipynb` in **Google Colab** or Jupyter.
2. Run the first cells to install and log in to W&B:
   ```python
   !pip install wandb -q
   import wandb
   wandb.login()
   ```
3. In **Challenge 1**, replace:
   ```python
   ENTITY = "khaldi-belkacem-esi-sba"
   ```
   with your own W&B username/team.
4. In **Challenge 2**, replace:
   ```python
   ENTITY = os.environ.get("WANDB_ENTITY", "your-wandb-entity")
   ```
   with your own W&B username/team, or set the `WANDB_ENTITY` environment variable.
5. Run the cells in order. The Challenge 2 part is self-contained and uses a built-in `scikit-learn` dataset, so it does not need `/content/sample_data`.

> The notebook was not executed here because it requires a personal W&B login/API key. The machine-learning logic was tested separately with the same `scikit-learn` code.

---

## Challenge 1 — Extra simulated metrics

### What the challenge asked for

Extend the simulated training loop to log:

1. a decaying learning rate,
2. validation accuracy and validation loss,
3. simulated CPU and GPU usage,
4. a derived “generalization gap”.

### What the solution does

The original loop only logged `acc` and `loss`. The solution keeps the same simulated values and adds:

| Metric | Formula / simulation | Meaning |
|---|---|---|
| `learning_rate` | `lr0 * 0.95 ** epoch` | Exponential learning-rate decay. |
| `val_acc` | `acc - random(0.02, 0.08)` | Validation accuracy is slightly lower than training accuracy. |
| `val_loss` | `loss + random(0.02, 0.10)` | Validation loss is slightly higher than training loss. |
| `cpu_usage` | `random(20, 80)` | Simulated CPU percentage. |
| `gpu_memory` | `random(1000, 8000)` | Simulated GPU memory in MB. |
| `generalization_gap` | `acc - val_acc` | How much worse validation is than training. A growing gap means overfitting. |

All metrics are logged in one `run.log({...}, step=epoch)` call, so the W&B charts share the same epoch axis.

### How to read it in W&B

- Put `acc` and `val_acc` on the same panel → training vs. validation.
- Put `loss` and `val_loss` on the same panel → check for overfitting.
- Plot `learning_rate` alone → it should decrease smoothly.
- Plot `generalization_gap` → it should stay small; a rising trend is a warning sign.
- Plot `cpu_usage` and `gpu_memory` → infrastructure monitoring.

The values are synthetic on purpose: the exercise is about **what to track**, not about training a real CNN.

---

## Challenge 2 — Full MLOps lifecycle on a new scenario

### The chosen scenario

| Item | Choice |
|---|---|
| Dataset | **Breast Cancer Wisconsin (Diagnostic)** from `sklearn.datasets` |
| Model | **Logistic Regression** (different from the tutorial's Random Forest) |
| Main metric | **F1-score** (plus accuracy and log-loss) |
| W&B project | `seds-breast-cancer-mlops` |
| Dataset artifact | `breast-cancer-dataset` |
| Model artifact | `breast-cancer-classifier` |

Why this choice is simple and valid:

- The dataset is built into `scikit-learn`, so there is no download, no missing file, and no Colab dependency.
- It is a binary classification problem (malignant vs. benign), so accuracy, F1, and log-loss are all natural metrics.
- Logistic Regression is fast, interpretable, and clearly different from Random Forest.
- The whole lifecycle runs in a few minutes.

### Phase 1 — Data preparation and versioning

The code:

1. Loads the dataset as a pandas DataFrame (569 rows, 30 features, 1 target).
2. Removes missing values and duplicate rows.
3. Performs a **stratified 80/20 train/test split**, so both sets keep the same class ratio.
4. Saves `train.csv` and `test.csv` into `breast_cancer_prepared/`.
5. Logs that folder as a W&B artifact named `breast-cancer-dataset`.

Why it matters: every later run downloads this artifact instead of reading a local file. If the cleaning or split changes, W&B creates a new artifact version (`v0`, `v1`, …). That is what makes experiments reproducible.

### Phases 2 & 3 — Sweep and experimentation

The sweep uses:

```python
method = "bayes"
metric = {"name": "val_f1", "goal": "maximize"}
parameters = {
    "C": {"distribution": "log_uniform_values", "min": 0.001, "max": 10.0},
    "class_weight": {"values": [None, "balanced"]},
}
```

Meaning:

- **Bayesian search** uses previous trials to propose better next values.
- **`C`** is the inverse regularization strength. Small `C` means strong regularization. A log-uniform range explores `0.001`, `0.01`, `0.1`, `1`, and `10` evenly.
- **`class_weight="balanced"`** gives more weight to the minority class.
- The model is a pipeline: `StandardScaler` → `LogisticRegression`. Scaling is inside the pipeline, so it is fit only on training data and does not leak test information.

Each trial logs `val_accuracy`, `val_f1`, and `val_log_loss`. Ten trials are run with `wandb.agent(..., count=10)`.

### Phase 4 — Best run and model registration

- `wandb.Api()` connects to W&B.
- `api.sweep("entity/project/sweep_id")` loads the sweep.
- `sweep.best_run()` returns the run with the highest `val_f1`.
- The winning hyperparameters are saved to `best_config.json` so Phase 6 can reuse them.
- The model is retrained with those hyperparameters and logged as a model artifact with the alias `production`.
- An optional `run.link_artifact(...)` call links it to the W&B Model Registry. If the registry does not exist yet, the `try/except` prints a message and the rest continues. The artifact is still versioned and tagged.

### Phase 5 — Monitoring

The solution loads the model tagged `production` and evaluates it on 10 simulated batches.

Each batch:

1. Samples 120 rows from the held-out test set.
2. Adds **increasing Gaussian noise** to the features. This simulates data drift.
3. Predicts and computes:
   - `production_accuracy`
   - `production_f1`
   - `production_log_loss`
   - `prediction_time_ms` (latency)
   - `drift_level`
   - `log_timestamp` (proper time axis)

As the drift level grows, F1 falls. In W&B you can plot `production_f1` against `log_timestamp` and see the degradation.

### Phase 6 — Automated retraining

The code:

1. Fetches all runs and keeps the latest `monitor` run.
2. Reads its last `production_f1` from `run.summary`.
3. Compares it with `THRESHOLD = 0.90`.
4. If F1 is healthy → it stops.
5. If F1 is below the threshold → it starts an `automated-retraining` run and:
   - simulates new labeled data arriving (30 % extra rows with tiny noise);
   - logs the enlarged dataset as a new `breast-cancer-dataset` version;
   - evaluates the old `production` model on the unchanged test set;
   - retrains the model on the updated training data using the best hyperparameters;
   - logs `previous_model_f1`, `retrained_model_f1`, and `improvement`;
   - logs the retrained model as a new model-artifact version with the `production` alias;
   - sends a W&B alert.

Important: retraining does **not** guarantee a better score. The exercise demonstrates the automated and traceable loop: **detect → version data → retrain → version model → compare**. A real system would only promote the new model if it passes a guarded validation check.

---

## What you should see in W&B

### Project

`https://wandb.ai/<your-entity>/seds-breast-cancer-mlops`

### Runs (grouped by `job_type`)

| `job_type` | What it represents |
|---|---|
| `data-preparation` | Dataset cleaning and artifact logging. |
| sweep trial runs | One run per hyperparameter combination. |
| `register-model` | Retraining the best config and logging the model. |
| `monitor` | Simulated production batches with drift. |
| `automated-retraining` | Retraining triggered by low F1. |

### Artifacts

| Artifact | Type | Versions |
|---|---|---|
| `breast-cancer-dataset` | dataset | initial split, updated data after retraining |
| `breast-cancer-classifier` | model | initial production model, retrained production model |

### Charts to include in a report

1. Dataset artifact page.
2. Sweep parallel-coordinates plot.
3. Best run summary with `val_f1`.
4. `production_f1` over `log_timestamp` during monitoring.
5. Retraining run with `previous_model_f1` vs. `retrained_model_f1`.
6. Model artifact page showing the `production` alias and multiple versions.

---

## Common issues

| Problem | Fix |
|---|---|
| `Entity 'your-wandb-entity' not found` | Replace `ENTITY` with your real W&B username/team. |
| `wandb.login()` asks for an API key | Create one at <https://wandb.ai/authorize> and paste it. |
| `run.link_artifact` fails | Create the registry in the W&B UI first, or ignore the warning: the artifact is still logged and tagged. |
| `permission denied` / artifact not found | Make sure `ENTITY` and `PROJECT` match exactly, including case. |
| Monitoring F1 never drops below 0.90 | Increase `num_batches` or start `drift_level` higher; the simulation is random. |
| Deprecation warning about `C` in new scikit-learn | The code still runs; `C` is the standard parameter in the scikit-learn versions used by Colab. |
| Part 2 fails outside Colab | Part 2 uses `/content/sample_data`. Challenge 2 does not; it uses `sklearn.datasets`. |
| Images in the original notebook do not load | The solved notebook uses the correct `Figures/...` paths and file extensions. |

---

## Why this satisfies the Challenge 2 deliverables

| Requirement | Where it is satisfied |
|---|---|
| Clean and preprocess a dataset | Phase 1: `dropna`, `drop_duplicates`, stratified split. |
| Log the dataset as a W&B artifact | Phase 1: `breast-cancer-dataset`. |
| Use a model different from RandomForest | `LogisticRegression`. |
| Define a sweep and track experiments | Phases 2 & 3: Bayesian sweep over `C` and `class_weight`. |
| Track accuracy/loss/F1 | `val_accuracy`, `val_f1`, `val_log_loss`. |
| Identify the best run | `sweep.best_run()`. |
| Simulate deployment | Phase 4: model artifact with `production` alias. |
| Monitor metrics over time | Phase 5: `production_*` metrics per batch. |
| Simulate new data and retrain | Phase 6: new dataset version + retrained model version. |
| Compare old and new model | `previous_model_f1`, `retrained_model_f1`, `improvement`. |
| Provide a W&B project link | `https://wandb.ai/<ENTITY>/seds-breast-cancer-mlops`. |

---

## Short explanation of the MLOps ideas behind the lab

- **Data versioning** makes results reproducible: the data is an artifact with a version, not an untracked local file.
- **Experiment tracking** records every hyperparameter and metric, so runs can be compared fairly.
- **Sweeps** automate the search for good hyperparameters instead of guessing.
- **Model registry/aliases** separate “a model file exists” from “this model is the one in production”.
- **Monitoring** checks that the model still performs well after deployment.
- **Automated retraining** closes the loop: when performance drops, the system versions new data, retrains, evaluates, and logs a new model.
