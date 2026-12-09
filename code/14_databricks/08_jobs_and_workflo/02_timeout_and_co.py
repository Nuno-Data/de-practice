# Jobs and Workflows: Timeout and cost alert from history

import statistics

minutes = [20, 22, 21, 25, 23, 24, 22, 40, 21, 23]
p95 = sorted(minutes)[round(0.95 * len(minutes)) - 1]
print(statistics.median(minutes), p95, p95 * 2, [m for m in minutes if m > 1.5 * statistics.median(minutes)])

# Output: 22.5 40 80 [40]. With ten runs the p95 is the maximum.
