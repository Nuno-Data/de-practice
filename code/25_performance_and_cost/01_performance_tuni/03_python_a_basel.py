# Performance Tuning Method: Python: a baseline with median and spread

import statistics

runs = [41.2, 39.8, 44.9, 40.5, 58.3]
print(statistics.median(runs), round(statistics.mean(runs), 1), max(runs) - min(runs))

# Output: 41.2 44.9 18.5. One slow outlier pulls the mean up, so compare medians and look at the spread before claiming a speed-up.
