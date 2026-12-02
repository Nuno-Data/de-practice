"""
Lesson 1: NumPy, the foundation of numeric Python.

Run it:  uv run python lessons/01_numpy.py
Read the code top to bottom; every print shows a concept.

Big idea: a NumPy array is a block of numbers that all share one type.
Math on the whole array happens in fast C code, not in a slow Python loop.
That is called "vectorization".
"""
import numpy as np

def section(title):
    print(f"\n=== {title} ===")

# ---------------------------------------------------------------------------
section("1. Creating arrays")
a = np.array([1, 2, 3, 4, 5])
print("a          =", a)
print("dtype      =", a.dtype)          # int64: every element has the same type
print("shape      =", a.shape)          # (5,): 1 dimension, 5 elements
print("zeros(3)   =", np.zeros(3))
print("arange     =", np.arange(0, 10, 2))      # like range(), but returns an array
print("linspace   =", np.linspace(0, 1, 5))     # 5 evenly spaced points from 0 to 1

# ---------------------------------------------------------------------------
section("2. Vectorized math (no loops!)")
prices = np.array([10.0, 20.0, 30.0])
print("prices * 1.23 =", prices * 1.23)  # applied to every element
print("prices ** 2   =", prices ** 2)
print("sum / mean    =", prices.sum(), prices.mean())

# The same thing in pure Python needs a loop:
print("python loop   =", [p * 1.23 for p in prices])

# ---------------------------------------------------------------------------
section("3. 2D arrays (matrices)")
m = np.array([[1, 2, 3],
              [4, 5, 6]])
print(m)
print("shape        =", m.shape)        # (rows, cols) = (2, 3)
print("m[0, 2]      =", m[0, 2])        # row 0, column 2 -> 3
print("m[:, 1]      =", m[:, 1])        # every row, column 1 -> [2 5]
print("sum per col  =", m.sum(axis=0))  # axis=0 collapses rows
print("sum per row  =", m.sum(axis=1))  # axis=1 collapses columns

# ---------------------------------------------------------------------------
section("4. Boolean masks: filtering without if statements")
temps = np.array([12, 25, 31, 8, 19, 33])
hot = temps > 24
print("temps > 24   =", hot)            # an array of True/False values
print("temps[hot]   =", temps[hot])     # keep only the True positions
print("how many hot =", hot.sum())      # True counts as 1

# ---------------------------------------------------------------------------
section("5. Broadcasting")
# NumPy stretches smaller arrays to match bigger ones when the shapes line up.
scores = np.array([[80, 90],
                   [70, 60],
                   [95, 85]])
bonus = np.array([5, 10])               # one bonus per column
print(scores + bonus)                   # bonus is added to every row

# Normalizing each column to the 0-1 range, a common data-prep step:
col_min = scores.min(axis=0)
col_max = scores.max(axis=0)
print("normalized:\n", (scores - col_min) / (col_max - col_min))

# ---------------------------------------------------------------------------
section("6. Random data (handy for testing pipelines)")
rng = np.random.default_rng(seed=42)    # a fixed seed gives the same numbers on every run
sample = rng.normal(loc=100, scale=15, size=1000)
print(f"mean={sample.mean():.1f}  std={sample.std():.1f}  min={sample.min():.1f}")

print("\nDone! Next: open src/learn_data_eng/exercises_numpy.py and solve the TODOs.")
