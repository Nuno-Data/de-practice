# Cosmos DB: Python: how even is a partition key

from collections import Counter

orders = [{"status": "open" if i % 10 == 0 else "done", "customer": i % 200} for i in range(2000)]
for key in ("status", "customer"):
    counts = Counter(o[key] for o in orders)
    print(key, len(counts), round(max(counts.values()) / len(orders) * 100, 1))

# Output: status 2 90.0, customer 200 0.5. The second number is the percent in the largest partition.
