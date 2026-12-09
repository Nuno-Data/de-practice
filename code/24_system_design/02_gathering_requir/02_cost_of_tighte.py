# Gathering Requirements: Cost of tighter freshness

runs_per_day = {"daily": 1, "hourly": 24, "every 5 min": 288}
fixed_overhead_min = 2
for name, runs in runs_per_day.items():
    print(name, runs * fixed_overhead_min, "minutes of overhead per day")

# Output: daily 2 / hourly 48 / every 5 min 576 minutes of overhead per day. Startup and scheduling overhead multiply with frequency, so freshness should be as tight as needed, not as tight as possible.
