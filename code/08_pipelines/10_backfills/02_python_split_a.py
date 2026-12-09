# Backfills: Python: split a date range

from datetime import date, timedelta

def chunks(start, end, days):
    while start < end:
        finish = min(start + timedelta(days=days), end)
        yield start, finish
        start = finish

result = list(chunks(date(2026, 1, 1), date(2026, 1, 11), 4))
print([(a.isoformat(), b.isoformat()) for a, b in result])

# Output: January 1 to 5, 5 to 9, and 9 to 11
