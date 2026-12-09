# Kafka Architecture: Brokers, Topics, Partitions: Python: partition by key

import zlib

partitions = [[] for _ in range(3)]
for key, value in [("A", 1), ("B", 2), ("A", 3)]:
    partitions[zlib.crc32(key.encode()) % 3].append((key, value))
a_values = [value for partition in partitions for key, value in partition if key == "A"]
print(a_values)

# Output: [1, 3]. The demonstration hash differs from Kafka's default hash.
