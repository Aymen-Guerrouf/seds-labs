# rocket

Small rocket-ship simulation package built for **SEDS Lab 3 — Challenge 4**
(packaging a custom module with `setup.py`).

## Installation

```bash
cd packages/rocket
pip install .
```

## Usage

```python
from rocket import Rocket, Shuttle, CircleRocket

r1 = Rocket(2, 3)
r2 = Rocket(2, 3)

r1.move_rocket(1, 2)          # relative move
print(r2.get_distance(r1))    # Euclidean distance between two rockets
print(r1 == r2)               # value equality via __eq__

s = Shuttle(x=0, y=0, flights_completed=3)
c = CircleRocket(1, 1, r=2)
print(c.get_area(), c.get_circumference())
```

## Contents

- `Rocket` — position, `move_rocket`, `get_distance`, value-based equality,
  hashing and readable `__str__`/`__repr__`.
- `Shuttle(Rocket)` — adds `flights_completed`.
- `CircleRocket(Rocket)` — adds radius, area and circumference.

## License

MIT — see `LICENSE.txt`.
