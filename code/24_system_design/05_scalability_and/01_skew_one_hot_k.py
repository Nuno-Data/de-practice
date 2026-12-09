# Scalability and Reliability: Skew: one hot key dominates

from collections import Counter
from zlib import crc32

keys = ["c1"] * 9000 + [f"c{i}" for i in range(2, 1002)]
load = Counter(crc32(k.encode()) % 8 for k in keys)
salted = Counter((crc32(k.encode()) + (i % 8 if k == "c1" else 0)) % 8 for i, k in enumerate(keys))
print(round(max(load.values()) / (len(keys) / 8), 1), round(max(salted.values()) / (len(keys) / 8), 1))

# Output: 7.3 1.0. Without salting the busiest worker gets 7.3 times an even share of the work; salting the hot key spreads it almost perfectly.
