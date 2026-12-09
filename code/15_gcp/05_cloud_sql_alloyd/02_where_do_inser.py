# Cloud SQL, AlloyDB and Spanner: Where do inserts go?

import hashlib
from collections import Counter

def split(key_hash, parts=4):
    return key_hash % parts

increasing = Counter(min(i // 2500, 3) for i in range(9000, 10000))
hashed = Counter(split(int(hashlib.md5(str(i).encode()).hexdigest(), 16)) for i in range(9000, 10000))
print(dict(increasing), max(hashed.values()) < 300)

# Output: {3: 1000} True. Increasing keys all reach the last range. Hashed keys are spread over all four.
