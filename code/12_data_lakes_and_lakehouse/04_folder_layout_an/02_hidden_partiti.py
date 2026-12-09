# Folder Layout and Partitioning: Hidden partitioning (simulation): filter on the timestamp

from datetime import datetime

files = {}
for id_, day in [(1, 1), (2, 2), (3, 3)]:
    ordered_at = datetime(2026, 1, day, 10)
    files.setdefault(ordered_at.date(), []).append((id_, ordered_at))

def scan(since):
    read = [rows for day, rows in files.items() if day >= since.date()]
    return len(read), [id_ for rows in read for id_, at in rows if at >= since]

print(len(files), scan(datetime(2026, 1, 3)))

# Output: 3 (1, [3]). Three files exist and one is read. The table knows that the partition is the day of ordered_at, so the query filters only the timestamp. This is a model of what Iceberg does.
