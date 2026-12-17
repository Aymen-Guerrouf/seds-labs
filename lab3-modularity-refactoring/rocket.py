# rocket.py -- final module (Challenge 4)
from math import sqrt, pi


class Rocket():
    # Rocket simulates a rocket ship for a game, or a physics simulation.

    def __init__(self, x=0, y=0):
        # Each rocket has an (x,y) position.
        self.x = x
        self.y = y

    def move_rocket(self, x_increment=0, y_increment=1):
        # Move the rocket; default = one unit up.
        self.x += x_increment
        self.y += y_increment

    def get_distance(self, other_rocket):
        # Distance from this rocket to another one.
        return sqrt((self.x - other_rocket.x) ** 2 +
                    (self.y - other_rocket.y) ** 2)

    # ---- added from Challenge 1 ----
    def __eq__(self, other):
        if not isinstance(other, Rocket):
            return NotImplemented
        return self.x == other.x and self.y == other.y

    def __hash__(self):
        # keep objects hashable now that __eq__ is defined
        return hash((self.x, self.y))

    def __str__(self):
        return f"A Rocket positioned at ({self.x},{self.y})"

    def __repr__(self):
        return f"Rocket({self.x},{self.y})"


class Shuttle(Rocket):
    # Shuttle simulates a space shuttle, which is really a reusable rocket.

    def __init__(self, x=0, y=0, flights_completed=0):
        super().__init__(x, y)
        self.flights_completed = flights_completed


class CircleRocket(Rocket):
    # A rocket shaped like a circle of radius r.

    def __init__(self, x=0, y=0, r=1):
        super().__init__(x, y)
        self.r = r

    def get_area(self):
        return pi * self.r ** 2

    def get_circumference(self):
        return 2 * pi * self.r

    def __repr__(self):
        return f"CircleRocket({self.x},{self.y},r={self.r})"
