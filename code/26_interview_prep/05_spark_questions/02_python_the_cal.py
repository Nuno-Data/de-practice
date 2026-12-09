# Spark Questions: Python: the calculation

import math

shuffle_gb, target_mb, cores = 800, 128, 320
parts = math.ceil(shuffle_gb * 1024 / target_mb)
print(parts, parts // cores)

# Output: 6400 20. About 6,400 partitions, 20 waves of tasks on 320 cores.
