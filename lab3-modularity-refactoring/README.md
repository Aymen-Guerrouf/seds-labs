# Lab 3 — Modularity, Readability & Refactoring

**Module:** SEDS (Software Engineering for Data Science) · ESI Sidi Bel Abbès

## Overview

Advanced Python software-engineering lab in three parts:

1. **Modularity** — OOP, inheritance, custom modules and packages.
2. **Readability** — PEP 8 conventions and `pycodestyle`.
3. **Refactoring** — cleaning poorly structured code and making it more
   readable, modular and extensible.

## What was solved

- **Challenge 1** — added `__eq__`, `__str__`, `__repr__` and distance methods
  to the `Rocket` class; created `Shuttle` and `CircleRocket` subclasses.
- **Challenge 3** — circle area/circumference functions with the `math` module.
- **Challenge 4** — packaged the final rocket module as an installable
  distribution (`setup.py`, `README.md`, `LICENSE.txt`).
- **Challenge 5** — implemented simple linear regression from scratch with
  NumPy as an installable package, and tested installation/import.
- **Refactoring** — restructured the polygon functions and the Fibonacci
  sequence example into clean, documented, class-based code.

## Packages built

| Package | Location | What it demonstrates |
|---|---|---|
| `simple_linreg` | `packages/simple_linreg/` | `SimpleLinearRegression` (`fit`, `predict`, `score`) using closed-form least squares; packaged with `setup.py` (distribution `aymen-linreg-lab3`) |
| `rocket` | `packages/rocket/` | `Rocket`, `Shuttle`, `CircleRocket` classes with equality, hashing, distance and geometry; distribution `rocket_aymen-lab3` |

Install either package locally:

```bash
cd packages/simple_linreg && pip install .
cd ../rocket && pip install .
```

## Files

| Path | Description |
|---|---|
| `SEDS_Lab3_SOLVED.ipynb` | Full solved notebook with explanations and outputs |
| `SEDS_Lab3.ipynb` | Original lab notebook (working version) |
| `rocket.py` | Final Rocket module imported by the notebook |
| `scripts/good_rocket.py`, `scripts/bad_rocket.py` | Before/after refactoring examples |
| `scripts/linreg_demo.py` | Standalone linear-regression demo |
| `packages/` | The two installable packages |
| `figures/` | Images referenced by the notebook |
| `SEDS_Lecture_03.pdf` | Lecture 3 slides |

## How to run

```bash
pip install notebook numpy
jupyter notebook SEDS_Lab3_SOLVED.ipynb   # run from this folder
```

## Skills

- Object-oriented programming, operator overloading and inheritance
- Writing modules and installable Python packages (`setup.py`)
- Numerical implementation from scratch with NumPy
- Code readability (PEP 8) and refactoring legacy code
