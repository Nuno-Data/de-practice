"""
NumPy exercises. Replace each `raise NotImplementedError` with your solution.

Check your work:  uv run pytest tests/test_numpy.py -v

Rule: no Python `for` loops! Use vectorized NumPy operations.
"""
import numpy as np


def celsius_to_fahrenheit(c: np.ndarray) -> np.ndarray:
    """Convert an array of Celsius temps to Fahrenheit (F = C * 9/5 + 32)."""
    raise NotImplementedError


def count_above(values: np.ndarray, threshold: float) -> int:
    """Return how many values are strictly greater than threshold.
    Hint: boolean mask + .sum()"""
    raise NotImplementedError


def replace_negatives(values: np.ndarray) -> np.ndarray:
    """Return a copy where every negative number is replaced with 0.
    Hint: np.where(condition, if_true, if_false)"""
    raise NotImplementedError


def row_totals(matrix: np.ndarray) -> np.ndarray:
    """Given a 2D array, return the sum of each row."""
    raise NotImplementedError


def zscore(values: np.ndarray) -> np.ndarray:
    """Standardize: (x - mean) / std. The result has mean 0 and std 1.
    This is used everywhere in data prep and ML."""
    raise NotImplementedError


def moving_average(values: np.ndarray, window: int) -> np.ndarray:
    """Return the moving average over `window` consecutive elements.
    For [1, 2, 3, 4, 5] with window=3 -> [2., 3., 4.]
    Hint: np.convolve(values, np.ones(window) / window, mode="valid")
    Bonus: try it with np.cumsum instead."""
    raise NotImplementedError
