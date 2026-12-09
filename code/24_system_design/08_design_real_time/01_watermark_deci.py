# Design: Real-Time Event Pipeline: Watermark decides when a window closes

from datetime import datetime, timedelta

window_end = datetime(2026, 12, 4, 10, 1)
max_delay = timedelta(minutes=2)
arrivals = [datetime(2026, 12, 4, 10, 2, 30), datetime(2026, 12, 4, 10, 3, 5)]
for max_event_time in arrivals:
    watermark = max_event_time - max_delay
    print(watermark.time(), "window 10:00-10:01 closed" if watermark >= window_end else "still open")

# Output: 10:00:30 still open / 10:01:05 window 10:00-10:01 closed. The window is emitted once the watermark passes its end; later events count as late.
