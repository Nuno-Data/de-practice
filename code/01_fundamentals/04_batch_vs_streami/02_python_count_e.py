# Batch vs Streaming: Python: count events in five-minute windows

from collections import Counter
from datetime import datetime

times = ["2026-01-01T10:01", "2026-01-01T10:04", "2026-01-01T10:07"]
counts = Counter()
for value in times:
    t = datetime.fromisoformat(value)
    counts[t.replace(minute=t.minute // 5 * 5)] += 1
for start, count in sorted(counts.items()):
    print(start.strftime("%H:%M"), count)

# Output: 10:00 2, then 10:05 1
