# Design: Lakehouse on the Cloud: Python: small files after streaming and compaction

import math

files_per_hour, avg_mb = 120, 4
daily_files = files_per_hour * 24
target_mb = 256
after = math.ceil(daily_files * avg_mb / target_mb)
print(daily_files, after)

# Output: 2880 45. Compacting a day of streaming output reduces 2,880 tiny files to 45 files of about 256 MB.
