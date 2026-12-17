# Lab 2 — Getting Started with Python & Jupyter Notebook

**Module:** SEDS (Software Engineering for Data Science) · ESI Sidi Bel Abbès

## Overview

Practical Python and Jupyter refresher: environment reproducibility, Python
syntax, built-in types and containers, the `math` module, and basic vectors /
matrices, plus a short Jupyter slideshow exercise.

## What was done

The solved notebook (`SEDS_Lab2_SOLVED.ipynb`) contains executed code and
outputs for the lab challenges:

- Conda virtual-environment setup and verification (Challenge 1)
- Variable types, naming rules and spotting invalid identifiers
- Free-fall distance and fall-time calculations
- Quadratic short-cut check with boolean logic
- `math` module functions (`ceil`, `floor`, `log`, `sqrt`, `factorial`, ...)
- Logistic population model `p(t)`
- String operations, list creation, methods, indexing and slicing
- Dictionaries and simple linear regression with `scipy.stats.linregress`
- Matrix/list-of-lists operations and `nbconvert` slideshow conversion

## Files

| File | Description |
|---|---|
| `SEDS_Lab2.ipynb` | Original lab notebook with the exercise statements |
| `SEDS_Lab2_SOLVED.ipynb` | My completed notebook with code and outputs |
| `SEDS_Lab2_SOLVED.slides.html` | Slideshow export of the solved notebook |
| `SEDS_Lecture_02.pdf` | Lecture 2 slides |
| `figures/` | Images referenced by the notebook |

## How to run

```bash
pip install notebook scipy
jupyter notebook SEDS_Lab2_SOLVED.ipynb
```

## Skills

- Python fundamentals and Jupyter workflow
- Using standard library and scientific packages (`math`, `scipy`)
- Basic data structures and reproducible environments
