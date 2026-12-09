# Partitioning and Clustering: Python: prune partitions

partitions = {f"2026-01-{day:02d}": day * 100 for day in range(1, 32)}
selected = {day: size for day, size in partitions.items() if "2026-01-10" <= day < "2026-01-13"}
print(len(selected), sum(selected.values()), sum(partitions.values()))

# Output: 3 partitions and 3300 units are read, compared with 49600 in total.
