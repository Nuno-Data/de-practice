# Row vs Columnar Storage: Runs after sorting

from itertools import groupby
import random

random.seed(5)
status = [random.choice("ABCDE") for _ in range(100_000)]
runs = lambda v: sum(1 for _ in groupby(v))
print(runs(status) > 75_000, runs(sorted(status)))

# Output: True 5. Sorted, the whole column is five pairs of value and count.
