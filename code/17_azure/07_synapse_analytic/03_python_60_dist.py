# Synapse Analytics: Python: 60 distributions and skew (simulation)

import zlib
from collections import Counter

def spread(keys):
    c = Counter(zlib.crc32(str(k).encode()) % 60 for k in keys)
    return len(c), max(c.values())

print(spread(range(60000)), spread([k % 3 for k in range(60000)]))

# Output: (60, 1053) (3, 20000). Customer number is nearly even, a key with three values uses three distributions.
