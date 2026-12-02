# Kafka Architecture: Brokers, Topics, Partitions: Python: changing partition count can move keys

import zlib

moved = [key for key in map(str, range(100)) if zlib.crc32(key.encode()) % 3 != zlib.crc32(key.encode()) % 4]
print(len(moved) > 0)

# Output: True. Adding partitions can affect key ordering across time.
