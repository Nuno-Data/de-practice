# Managed Service for Apache Spark (formerly Dataproc): Python: estimate parallel waves

import math

partitions, slots, seconds = 400, 40, 20
print(math.ceil(partitions / slots) * seconds)

# Output: 200 seconds with perfectly equal tasks and no overhead
