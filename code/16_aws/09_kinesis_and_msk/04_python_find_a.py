# Kinesis and MSK: Python: find a hot shard

import zlib

keys = ["popular"] * 80 + [f"k{number}" for number in range(20)]
counts = [0] * 4
for key in keys:
    counts[zlib.crc32(key.encode()) % 4] += 1
print(max(counts) >= 80)

# Output: True
