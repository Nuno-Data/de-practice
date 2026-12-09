# Cosmos DB: Synthetic key with buckets

from collections import Counter
import zlib

def key(customer, order, buckets=8):
    return f"{customer}-{zlib.crc32(str(order).encode()) % buckets}"

counts = Counter(key("big", o) for o in range(8000))
print(len(counts), max(counts.values()) < 1300)

# Output: 8 True. Reading all orders of the customer now needs eight queries.
