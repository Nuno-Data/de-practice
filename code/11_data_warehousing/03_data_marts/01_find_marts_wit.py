# Data Marts: Find marts without readers

from datetime import date

last_read = {"sales": date(2026, 3, 1), "old_campaign": date(2025, 9, 1), "stock": date(2026, 2, 20)}
today = date(2026, 3, 2)
print([m for m, d in last_read.items() if (today - d).days > 90])

# Output: ['old_campaign']
