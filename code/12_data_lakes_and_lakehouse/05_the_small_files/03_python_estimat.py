# The Small Files Problem and Compaction: Python: estimate target files

import math

data_gb, target_mb = 20, 512
print(math.ceil(data_gb * 1024 / target_mb))

# Output: 40
