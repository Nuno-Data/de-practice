# Folder Layout and Partitioning: Python: compare partition choices

daily_gb = 2
for name, partitions in [("day", 1), ("day and city", 20), ("day and customer", 10_000)]:
    print(name, round(daily_gb * 1024 / partitions, 2), "MB")

# Output: 2048.0, 102.4 and 0.2 MB. The last choice creates tiny partitions.
