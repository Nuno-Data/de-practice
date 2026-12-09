# Performance Tuning Method: Testing whether a speed-up is real

import statistics

before = [40.1, 42.3, 39.8, 41.0, 43.2]
after = [36.9, 38.1, 35.7, 37.4, 39.0]
gain = 1 - statistics.median(after) / statistics.median(before)
noise = (max(before) - min(before)) / statistics.median(before)
print(round(gain, 3), round(noise, 3), gain > noise)

# Output: 0.088 0.083 True. A 9 percent gain is barely above the 8 percent run-to-run noise; more runs are needed before claiming it.
