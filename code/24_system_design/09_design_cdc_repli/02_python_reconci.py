# Design: CDC Replication Platform: Python: reconciliation

source = {"orders": 1_204_550, "customers": 88_120}
target = {"orders": 1_204_550, "customers": 88_097}
print({t: source[t] - target[t] for t in source if source[t] != target[t]})

# Output: {'customers': 23}. 23 rows missing: investigate before consumers notice.
