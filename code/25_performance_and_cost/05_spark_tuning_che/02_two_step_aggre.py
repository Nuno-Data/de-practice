# Spark Tuning Checklist: Two-step aggregation with a salt

from collections import Counter

rows = ["hot"] * 10000 + ["cold"] * 50
step1 = Counter((k, i % 16) for i, k in enumerate(rows))
step2 = Counter()
for (k, _), n in step1.items():
    step2[k] += n
print(max(step1.values()), dict(step2))

# Output: 625 {'hot': 10000, 'cold': 50}. The first step spreads the hot key over 16 groups of at most 625 rows; the second step combines the partial counts into the correct totals.
