# Retries, Catchup and Backfills: Python: list missed intervals

from datetime import date, timedelta

start, today = date(2026, 1, 1), date(2026, 1, 6)
completed = {date(2026, 1, 1), date(2026, 1, 3)}
missing = [start + timedelta(days=n) for n in range((today - start).days) if start + timedelta(days=n) not in completed]
print([day.isoformat() for day in missing])

# Output: January 2, 4 and 5
