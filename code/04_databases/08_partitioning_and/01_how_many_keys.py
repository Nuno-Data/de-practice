# Partitioning and Sharding: How many keys move?

from zlib import crc32

keys = [crc32(f"k{i}".encode()) for i in range(100_000)]
moved = sum(k % 4 != k % 5 for k in keys) / len(keys)
print(round(moved, 2), round(1 - 0.99 ** 100, 2))

# Output: 0.8 0.63. Four of five keys move, and 63 percent of requests to all 100 shards meet a slow one.
