# Kafka Architecture: Brokers, Topics, Partitions: Adding partitions moves keys

from zlib import crc32

keys = [f"customer{i}" for i in range(1000)]
moved = sum(crc32(k.encode()) % 12 != crc32(k.encode()) % 16 for k in keys) / len(keys)
print(0.65 < moved < 0.85)

# Output: True. About three quarters of the keys change partition when going from 12 to 16.
