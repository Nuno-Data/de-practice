# Unit and Integration Testing for Pipelines: A property that must always hold

import random

def dedupe(rows):
    return list({r["id"]: r for r in rows}.values())

random.seed(1)
ok = True
for _ in range(200):
    rows = [{"id": random.randint(1, 20)} for _ in range(random.randint(0, 30))]
    out = dedupe(rows)
    ok &= len(out) <= len(rows) and len(out) == len({r["id"] for r in rows}) and dedupe(out) == out
print(ok)

# Output: True. Smaller or equal, one row per id, and applying it twice changes nothing.
