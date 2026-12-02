# Partitioning, Repartition and Coalesce: Estimate a starting count

import math

data_bytes, target_bytes = 50 * 1024**3, 128 * 1024**2
print(math.ceil(data_bytes / target_bytes))

# Output: 400. This is only a starting point, so measure task size and time.
