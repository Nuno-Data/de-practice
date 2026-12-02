# Late and Duplicate Data: Python: decide whether an event is late

from datetime import datetime, timedelta

events = [datetime(2026, 1, 1, 10, 0), datetime(2026, 1, 1, 10, 20), datetime(2026, 1, 1, 10, 5)]
max_seen = datetime.min
decisions = []
for event_time in events:
    watermark = max_seen - timedelta(minutes=10) if max_seen != datetime.min else datetime.min
    decisions.append("late" if event_time < watermark else "accept")
    max_seen = max(max_seen, event_time)
print(decisions)

# Output: ['accept', 'accept', 'late']. This is a simplified watermark.
