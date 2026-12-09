# Design: Real-Time Event Pipeline: Python: tumbling windows by event time with a watermark

events = [("2026-12-04 10:00:05", 1), ("2026-12-04 10:00:58", 1), ("2026-12-04 10:01:10", 1), ("2026-12-04 10:00:40", 1)]
from collections import Counter
counts = Counter(ts[:16] for ts, _ in events)
watermark = "2026-12-04 10:01:10"
late_allowed_minute = "2026-12-04 10:00"
print(dict(counts), "late event still accepted:", "2026-12-04 10:00:40"[:16] >= late_allowed_minute)

# Output: {'2026-12-04 10:00': 3, '2026-12-04 10:01': 1} late event still accepted: True. The 10:00:40 event arrived after 10:01:10 but is counted in its own window.
