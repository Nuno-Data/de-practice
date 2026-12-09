# Jobs, Stages and Tasks: Predict the partitions of a file read

import math

def read_tasks(total_mb, files, splittable=True, target_mb=128):
    return files if not splittable else max(1, math.ceil(total_mb / target_mb))

print(read_tasks(10_240, 10), read_tasks(10_240, 1, splittable=False))

# Output: 80 tasks for splittable data, but only 1 for a single gzip file. This simplified estimate ignores packing of small files.
