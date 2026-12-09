# What Orchestration Solves: The quiet failure, caught from outside

from datetime import datetime, timedelta

def freshness_alert(last_success, now, expected_every, grace):
    late = now - last_success - expected_every
    return "ok" if late <= grace else f"stale by {late}"

now = datetime(2026, 1, 3, 9, 0)
day, grace = timedelta(days=1), timedelta(hours=2)
print(freshness_alert(datetime(2026, 1, 2, 8, 0), now, day, grace))
print(freshness_alert(datetime(2026, 1, 1, 8, 0), now, day, grace))

# Output: ok, then stale by 1 day, 1:00:00. No task failed on the second day, as nothing ran.
