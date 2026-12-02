# Batch Ingestion: Python: build non-overlapping windows

from datetime import date, timedelta

start = date(2026, 1, 1)
windows = [(start + timedelta(days=n), start + timedelta(days=n + 1)) for n in range(3)]
print(all(left[1] == right[0] for left, right in zip(windows, windows[1:])))
print(windows[0][0], windows[0][1])

# Output: True, then 2026-01-01 2026-01-02
