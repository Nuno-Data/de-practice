# Redshift Fundamentals: Files and slices

import math

def load_minutes(total_gb, files, slices, gb_per_min_per_slice=1):
    per_file = total_gb / files
    rounds = math.ceil(files / slices)
    return rounds * per_file / gb_per_min_per_slice

print(load_minutes(64, 1, 16), load_minutes(64, 16, 16), load_minutes(64, 17, 16) > load_minutes(64, 16, 16))

# Output: 64.0 4.0 True. One file uses one slice, and 17 files need a second round. Simplified: some formats can be split.
