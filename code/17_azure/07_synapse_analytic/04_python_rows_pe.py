# Synapse Analytics: Python: rows per columnstore segment

rows, distributions = 60_000_000, 60
for partitions in (1, 100):
    print(partitions, rows // distributions // partitions)

# Output: 1 1000000, 100 10000. Too many partitions give bad segments.
