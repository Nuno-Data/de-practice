# OPTIMIZE, VACUUM and Liquid Clustering: Sorting by one column helps that column only

import random

random.seed(1)
rows = [(random.randrange(100), random.randrange(100)) for _ in range(10_000)]

def files_read(files, col, value):
    return sum(min(r[col] for r in f) <= value <= max(r[col] for r in f) for f in files)

by_a = sorted(rows)
sorted_files = [by_a[i:i + 500] for i in range(0, len(by_a), 500)]
groups = {}
for a, b in rows:
    groups.setdefault((a // 25, b // 20), []).append((a, b))
clustered = list(groups.values())
print(len(sorted_files), [files_read(sorted_files, c, 42) for c in (0, 1)])
print(len(clustered), [files_read(clustered, c, 42) for c in (0, 1)])

# Output: 20 [1, 20], then 20 [5, 4]. A full sort is perfect for the first column and useless for the second. Grouping by both, similar to the idea of clustering, skips most files for either.
