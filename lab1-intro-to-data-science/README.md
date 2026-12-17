# Lab 1 — Introduction to Data Science

**Module:** SEDS (Software Engineering for Data Science) · ESI Sidi Bel Abbès

## Overview

Introductory lab built around an interactive multiple-choice quiz that checks
understanding of the data-science concepts from Lecture 1 (definitions,
roles, history, tools and workflows).

## Contents

- `SEDS_Lab1.ipynb` — the notebook: runs `quiz.py` to display the interactive
  quiz widgets.
- `quiz.py` — question bank and quiz functions built with `ipywidgets`.
- `_widgets.py` — helper for creating multiple-choice widgets.
- `figures/` — ESI SBA logo used in the notebook header.

## How to run

```bash
pip install notebook ipywidgets
jupyter notebook SEDS_Lab1.ipynb
```

Run the cell that executes `%run quiz.py`; the quiz outputs are already saved
in the notebook.

## Skills

- Data-science fundamentals
- Interactive notebooks with `ipywidgets`
