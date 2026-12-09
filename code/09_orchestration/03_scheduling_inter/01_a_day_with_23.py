# Scheduling, Intervals and Time Zones: A day with 23 hours and one with 25

from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

def day_hours(day, zone="Europe/Lisbon"):
    z = ZoneInfo(zone)
    start = datetime(day.year, day.month, day.day, tzinfo=z).astimezone(timezone.utc)
    nxt = day + timedelta(days=1)
    end = datetime(nxt.year, nxt.month, nxt.day, tzinfo=z).astimezone(timezone.utc)
    return (end - start).total_seconds() / 3600

print([day_hours(d) for d in (date(2026, 3, 29), date(2026, 6, 1), date(2026, 10, 25))])

# Output: [23.0, 24.0, 25.0]
