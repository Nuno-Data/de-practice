# Privacy and GDPR: Python: request deadline

from datetime import date

received = date(2026, 1, 31)
month = received.month % 12 + 1
year = received.year + (received.month == 12)
import calendar
due = date(year, month, min(received.day, calendar.monthrange(year, month)[1]))
print(due)

# Output: 2026-02-28. One month from the end of January ends on the last day of February.
