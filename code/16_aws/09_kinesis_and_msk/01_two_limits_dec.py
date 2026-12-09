# Kinesis and MSK: Two limits decide the shards

import math

def shards(records_s, kb, margin=1.25):
    by_bytes = records_s * kb / 1024
    by_count = records_s / 1000
    return math.ceil(by_bytes), math.ceil(by_count), math.ceil(max(by_bytes, by_count) * margin)

print(shards(5000, 0.5), shards(800, 10))

# Output: (3, 5, 7) (8, 1, 10). By bytes, by count, and with a margin.
