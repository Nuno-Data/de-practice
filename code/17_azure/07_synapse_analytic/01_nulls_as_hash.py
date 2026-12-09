# Synapse Analytics: Nulls as hash key

import zlib
from collections import Counter

keys = [None if i % 4 == 0 else i for i in range(60000)]
c = Counter(0 if k is None else zlib.crc32(str(k).encode()) % 60 for k in keys)
print(c[0] > 15000, round(c[0] / (len(keys) / 60), 1))

# Output: True 15.7. One distribution has almost 16 times the average, and the query waits for it.
