# Scheduling, Intervals and Time Zones: Python: calculate a business-day interval

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

zone = ZoneInfo("Europe/Lisbon")
start = datetime(2026, 3, 29, tzinfo=zone)
end = datetime(2026, 3, 30, tzinfo=zone)
elapsed = end.astimezone(ZoneInfo("UTC")) - start.astimezone(ZoneInfo("UTC"))
print(elapsed)

# Output: 23:00:00, because clocks move forward that day
