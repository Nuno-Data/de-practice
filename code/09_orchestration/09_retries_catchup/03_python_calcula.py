# Retries, Catchup and Backfills: Python: calculate retry waits

base, maximum = 60, 300
print([min(maximum, base * 2 ** attempt) for attempt in range(5)])

# Output: [60, 120, 240, 300, 300] seconds before jitter
