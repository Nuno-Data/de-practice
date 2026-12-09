# Benchmarking and Load Testing: Compare runs with medians

import statistics

a = [1.21, 1.19, 1.25, 1.22, 1.20]
b = [1.05, 1.42, 0.98, 1.39, 1.01]
print(statistics.median(a), statistics.median(b), round(max(b) - min(b), 2))

# Output: 1.21 1.05 0.44. Option B has a better median but much more variation, so its p95 is worse; which matters depends on the SLO.
