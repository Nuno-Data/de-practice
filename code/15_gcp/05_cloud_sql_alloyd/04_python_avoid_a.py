# Cloud SQL, AlloyDB and Spanner: Python: avoid an increasing hot key

import zlib

keys = [f"order-{number}" for number in range(1000)]
buckets = {zlib.crc32(key.encode()) % 8 for key in keys}
print(len(buckets))

# Output: 8
