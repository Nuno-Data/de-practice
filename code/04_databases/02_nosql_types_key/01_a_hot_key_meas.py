# NoSQL Types: Key-Value, Document, Column-Family, Graph: A hot key, measured

from collections import Counter
from zlib import crc32

def spread(keys, nodes=4):
    c = Counter(crc32(k.encode()) % nodes for k in keys)
    return round(max(c.values()) / (len(keys) / nodes), 1)

by_day = ["2026-01-01"] * 8000
by_device = [f"dev{i % 500}#2026-01-01" for i in range(8000)]
print(spread(by_day), spread(by_device) < 1.3)

# Output: 4.0 True. With the date as key, one of four nodes receives four times the average, that is everything.
