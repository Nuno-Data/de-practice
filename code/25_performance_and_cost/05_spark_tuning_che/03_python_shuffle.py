# Spark Tuning Checklist: Python: shuffle partitions from data size

import math

shuffle_gb = 300
target_mb = 150
cores = 400
parts = math.ceil(shuffle_gb * 1024 / target_mb)
print(parts, math.ceil(parts / cores))

# Output: 2048 6. About 2,000 partitions of 150 MB, run in 6 waves on 400 cores. The default of 200 would make 1.5 GB partitions and spill.
