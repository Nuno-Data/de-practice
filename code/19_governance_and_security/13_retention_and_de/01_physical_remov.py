# Retention and Deletion: Physical removal waits for vacuum

from datetime import date, timedelta

deleted_on = date(2026, 12, 1)
vacuum_retention, vacuum_every = timedelta(days=7), timedelta(days=7)
print(deleted_on + vacuum_retention + vacuum_every)

# Output: 2026-12-15. Worst case date when the deleted rows are physically gone.
