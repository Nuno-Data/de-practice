# Microsoft Fabric and OneLake: Debt from smoothing

capacity_cu = 8
jobs_cu_seconds = [300_000, 250_000, 260_000]
daily_budget = capacity_cu * 86_400
print(daily_budget, sum(jobs_cu_seconds), round(sum(jobs_cu_seconds) / daily_budget * 100))

# Output: 691200 810000 117. Background work alone needs 117 percent of the day, so throttling follows.
