# Retention and Log Compaction: Python: simplified compaction

log = [(0, "A", 10), (1, "B", 20), (2, "A", 30), (3, "B", None)]
latest = {}
for offset, key, value in log:
    latest[key] = (offset, value)
print(sorted((offset, key, value) for key, (offset, value) in latest.items()))

# Output: [(2, 'A', 30), (3, 'B', None)]. The tombstone remains temporarily.
