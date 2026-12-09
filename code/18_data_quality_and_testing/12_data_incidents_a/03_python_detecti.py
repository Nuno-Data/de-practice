# Data Incidents and Root Cause Analysis: Python: detection and resolution times

from datetime import datetime as dt

start, detected, resolved = dt(2026, 12, 3, 2, 0), dt(2026, 12, 3, 9, 30), dt(2026, 12, 3, 13, 0)
print((detected - start).seconds / 3600, (resolved - detected).seconds / 3600)

# Output: 7.5 3.5 hours. Detection was the slow part.
