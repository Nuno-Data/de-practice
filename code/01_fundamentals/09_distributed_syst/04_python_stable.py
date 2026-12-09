# Distributed Systems Basics: Python: stable partitioning by key

import zlib

def partition_for(key, partitions):
    return zlib.crc32(key.encode()) % partitions

assert partition_for("customer-7", 4) == partition_for("customer-7", 4)
print(0 <= partition_for("customer-7", 4) < 4)

# Output: True
