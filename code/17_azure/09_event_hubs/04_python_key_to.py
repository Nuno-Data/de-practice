# Event Hubs: Python: key to partition

import zlib

def partition(key, count=4):
    return zlib.crc32(key.encode()) % count

print([partition(k) for k in ("car-1", "car-2", "car-1", "car-3")])

# Output: [1, 3, 1, 1]. The same key always gets the same partition. The real hash function is different.
