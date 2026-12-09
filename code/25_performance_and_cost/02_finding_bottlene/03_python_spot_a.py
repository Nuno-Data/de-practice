# Finding Bottlenecks: Python: spot a straggler task

import statistics

tasks = [12, 11, 13, 12, 14, 11, 12, 190]
med = statistics.median(tasks)
print(med, [t for t in tasks if t > 3 * med])

# Output: 12.0 [190]. One task takes 16 times the median: classic skew or one huge file.
