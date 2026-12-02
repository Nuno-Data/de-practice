# Scheduling, Intervals and Time Zones: Python: find a repeated local hour

from datetime import datetime
from zoneinfo import ZoneInfo

zone = ZoneInfo("Europe/Lisbon")
first = datetime(2026, 10, 25, 1, 30, tzinfo=zone, fold=0)
second = datetime(2026, 10, 25, 1, 30, tzinfo=zone, fold=1)
print(first.utcoffset() != second.utcoffset())

# Output: True. This local time occurs twice.
