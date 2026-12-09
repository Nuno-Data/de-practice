# Data Lineage: Find the likely root cause

parents = {"dash": ["fct"], "fct": ["stg_a", "stg_b"], "stg_a": ["raw_a"], "stg_b": ["raw_b"], "raw_a": [], "raw_b": []}
healthy = {"dash": False, "fct": False, "stg_a": True, "stg_b": False, "raw_a": True, "raw_b": True}
print([n for n in parents if not healthy[n] and all(healthy[p] for p in parents[n])])

# Output: ['stg_b']. Its parents are healthy, so the problem started there.
