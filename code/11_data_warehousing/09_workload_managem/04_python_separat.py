# Workload Management and Concurrency: Python: separate queue and run time

jobs = [(0, 10), (0, 5), (2, 3)]
finish = 0
result = []
for arrived, duration in jobs:
    started = max(arrived, finish)
    finish = started + duration
    result.append((started - arrived, duration, finish - arrived))
print(result)

# Output: waits are 0, 10 and 13.
