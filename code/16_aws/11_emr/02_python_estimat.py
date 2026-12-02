# EMR: Python: estimate task waves

import math

tasks, cores, seconds = 600, 100, 30
print(math.ceil(tasks / cores) * seconds)

# Output: 180 seconds before overhead and skew
