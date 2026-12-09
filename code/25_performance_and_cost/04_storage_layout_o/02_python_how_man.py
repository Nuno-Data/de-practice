# Storage Layout Optimization: Python: how many files should a partition have

import math

partition_gb = 42
target_file_mb = 512
print(math.ceil(partition_gb * 1024 / target_file_mb))

# Output: 84. About 84 files of 512 MB, not 20,000 tiny files.
