# Benchmarking and Load Testing: Python: percentiles, not averages

import statistics

lat = [120] * 90 + [400] * 8 + [3000] * 2
q = statistics.quantiles(lat, n=100)
print(round(statistics.mean(lat)), q[49], q[94], q[98])

# Output: 200 120.0 400.0 3000.0. The average of 200 ms looks fine, but 1 in 50 requests takes about 3 seconds.
