# Reconciliation and Source-to-Target Checks: Python: row hashes

import hashlib

def row_hash(row):
    return hashlib.sha256("|".join("" if v is None else str(v) for v in row).encode()).hexdigest()[:8]

src = {1: (1, "Ana", 10.0), 2: (2, "Rui", 20.0)}
tgt = {1: (1, "Ana", 10.0), 2: (2, "Rui", 21.0)}
print([k for k in src if row_hash(src[k]) != row_hash(tgt[k])])

# Output: [2]
