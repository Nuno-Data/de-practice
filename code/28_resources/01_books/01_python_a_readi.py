# Books: Python: a reading plan that finishes on time

import math
from datetime import date, timedelta

pages_left, pages_per_day, rest_days_per_week = 420, 20, 1
reading_days = math.ceil(pages_left / pages_per_day)
calendar_days = reading_days + math.ceil(reading_days / (7 - rest_days_per_week)) * rest_days_per_week
print(reading_days, date(2026, 12, 5) + timedelta(days=calendar_days))

# Output: 21 2026-12-30. Twenty pages a day with one rest day a week finishes a 420-page book in 25 days.
