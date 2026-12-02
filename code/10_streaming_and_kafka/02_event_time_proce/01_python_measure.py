# Event Time, Processing Time and Watermarks: Python: measure delay

from datetime import datetime

event = datetime.fromisoformat("2026-01-01T10:00:00+00:00")
processed = datetime.fromisoformat("2026-01-01T10:02:30+00:00")
print((processed - event).total_seconds())

# Output: 150.0 seconds
