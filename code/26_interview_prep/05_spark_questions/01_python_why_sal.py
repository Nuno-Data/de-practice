# Spark Questions: Python: why salting works (plain Python simulation)

from collections import Counter

keys = ["us"] * 9000 + ["de"] * 600 + ["fr"] * 400
plain = Counter(keys)
salted = Counter((k, i % 10) if k == "us" else (k, 0) for i, k in enumerate(keys))
print(max(plain.values()), max(salted.values()))

# Output: 9000 900. The largest task shrinks ten times; the small side of a join must be duplicated for each salt value.
