# Backfills: Time, cost and safety

import math

def plan(days, minutes, parallel, retry_rate, cost_per_minute):
    runs = days * (1 + retry_rate)
    hours = math.ceil(runs / parallel) * minutes / 60
    return round(hours, 1), round(runs * minutes * cost_per_minute, 2)

print(plan(1095, 4, 5, 0.05, 0.1), plan(1095, 4, 10, 0.05, 0.1))

# Output: (15.3, 459.9) and (7.7, 459.9). With invented prices, double parallelism halves the time, and the compute cost stays the same.
