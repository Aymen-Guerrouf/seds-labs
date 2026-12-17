# simple_linreg

Simple linear regression implemented from scratch with NumPy
(SEDS Lab 3 — Challenge 5).

## Installation

```bash
cd packages/simple_linreg
pip install .
```

## Usage

```python
from simple_linreg import SimpleLinearRegression

model = SimpleLinearRegression().fit([1, 2, 3, 4], [3, 5, 7, 9])
model.predict([5])      # array([11.])
model.b0, model.b1      # (1.0, 2.0)
model.score([1, 2, 3, 4], [3, 5, 7, 9])   # R^2
```

## License

MIT — see `LICENSE.txt`.
