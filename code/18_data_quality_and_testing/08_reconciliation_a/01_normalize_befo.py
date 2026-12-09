# Reconciliation and Source-to-Target Checks: Normalize before hashing

import hashlib
from decimal import Decimal

def h(row):
    norm = ["\\N" if v is None else str(Decimal(str(v)).quantize(Decimal("0.01"))) if isinstance(v, float) else str(v).strip() for v in row]
    return hashlib.md5("\x1f".join(norm).encode()).hexdigest()[:8]

print(h((1, 10.5, "Ana ")) == h((1, 10.50, "Ana")), h((1, None, "")) == h((1, "", "")))

# Output: True False. Same values with different formatting match, while null and empty stay different.
