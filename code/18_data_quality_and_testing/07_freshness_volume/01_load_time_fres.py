# Freshness, Volume and Completeness Checks: Load time fresh, event time stale

from datetime import datetime as dt

now = dt(2026, 12, 4, 9, 0)
last_load, last_event = dt(2026, 12, 4, 8, 55), dt(2026, 12, 3, 14, 0)
print((now - last_load).seconds // 60, round((now - last_event).total_seconds() / 3600, 1))

# Output: 5 19.0. The pipeline ran 5 minutes ago, but the newest event is 19 hours old.
