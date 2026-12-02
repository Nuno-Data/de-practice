# Partitioning and Sharding: Python: detect skew

from collections import Counter

keys = ["big"] * 8 + ["small-1", "small-2"]
counts = Counter(keys)
print(counts.most_common(1), max(counts.values()) / len(keys))

# Output: [('big', 8)] 0.8
