# Jobs, CronJobs and Resource Limits: Indexed job: one partition per pod

from datetime import date, timedelta

start, completions = date(2026, 11, 1), 30
def partition_for(index):
    return (start + timedelta(days=index)).isoformat()

print(partition_for(0), partition_for(29), completions)

# Output: 2026-11-01 2026-11-30 30. A 30-day backfill as an Indexed Job: pod i processes day i, with parallelism controlling how many run at once.
