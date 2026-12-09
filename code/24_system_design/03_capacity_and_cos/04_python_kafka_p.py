# Capacity and Cost Estimation: Python: Kafka partitions

import math

peak_mb_s = 28_935 * 1.0 / 1024
per_partition_mb_s = 5
consumer_rate_mb_s = 2
print(math.ceil(peak_mb_s / per_partition_mb_s), math.ceil(peak_mb_s / consumer_rate_mb_s))

# Output: 6 15. Producers need 6 partitions, but slower consumers need 15: choose the larger, rounded up with headroom (for example 24).
