# Kinesis and MSK: Python: estimate provisioned shards

import math

records, average_kb = 8000, 0.5
megabytes = records * average_kb / 1000
print(max(math.ceil(records / 1000), math.ceil(megabytes)))

# Output: 8 before headroom and hot-key effects
