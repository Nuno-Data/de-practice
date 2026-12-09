# Spark Tuning Checklist: Python: salting a hot key

import zlib

keys = ["a"] * 9000 + ["b"] * 500 + ["c"] * 500
buckets = 8
salted = {}
for i, k in enumerate(keys):
    sk = (k, i % buckets) if k == "a" else (k, 0)
    salted[sk] = salted.get(sk, 0) + 1
print(max(salted.values()), len(salted))

# Output: 1125 10. The hot key is split across 8 salt values, so the largest group drops from 9,000 to 1,125 rows. The other side of the join must be repeated once per salt value.
