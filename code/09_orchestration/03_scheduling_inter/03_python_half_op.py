# Scheduling, Intervals and Time Zones: Python: half-open daily intervals

from datetime import date, timedelta

def interval(day):
    return day, day + timedelta(days=1)

first, second = interval(date(2026, 1, 1)), interval(date(2026, 1, 2))
print(first[1] == second[0])

# Output: True
