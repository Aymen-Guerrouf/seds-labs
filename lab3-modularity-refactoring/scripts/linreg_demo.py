# Quick in-notebook version of the regression model (the full PACKAGE with
# setup.py / LICENSE / README is in the separate folder `simple_linreg/`).
import numpy as np


class SimpleLinearRegression:
    """y = b0 + b1 * x, fitted with the closed-form least-squares solution."""

    def __init__(self):
        self.b0 = None   # intercept
        self.b1 = None   # slope

    def fit(self, x, y):
        x, y = np.asarray(x, float), np.asarray(y, float)
        x_mean, y_mean = x.mean(), y.mean()
        self.b1 = ((x - x_mean) * (y - y_mean)).sum() / ((x - x_mean) ** 2).sum()
        self.b0 = y_mean - self.b1 * x_mean
        return self

    def predict(self, x):
        return self.b0 + self.b1 * np.asarray(x, float)

    def score(self, x, y):
        # R^2 = 1 - SS_res / SS_tot
        y = np.asarray(y, float)
        ss_res = ((y - self.predict(x)) ** 2).sum()
        ss_tot = ((y - y.mean()) ** 2).sum()
        return 1 - ss_res / ss_tot
