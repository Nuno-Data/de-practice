# Distributed Systems Basics: Python: partition, count and combine

from collections import Counter
from concurrent.futures import ThreadPoolExecutor

partitions = [["spark", "sql"], ["sql", "kafka"], ["sql"]]
with ThreadPoolExecutor() as pool:
    partial_counts = list(pool.map(Counter, partitions))
print(sum(partial_counts, Counter())["sql"])

# Output: 3. The threads only imitate separate workers.
