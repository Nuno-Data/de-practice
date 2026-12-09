# Azure Data Factory: Python: tumbling windows for a backfill

from datetime import datetime, timedelta

start, end = datetime(2026, 12, 1, 0), datetime(2026, 12, 1, 4)
windows = []
while start < end:
    windows.append((start.hour, (start + timedelta(hours=1)).hour))
    start += timedelta(hours=1)
print(windows)

# Output: [(0, 1), (1, 2), (2, 3), (3, 4)]
