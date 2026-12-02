# Partitioning and Sharding: Python: spread a hot key with a stable salt

import zlib

def salted_key(key, event_id, buckets=4):
    return f"{key}#{zlib.crc32(event_id.encode()) % buckets}"

keys = {salted_key("big", f"event-{i}") for i in range(100)}
print(len(keys))

# Output: 4. Reads must combine the buckets.
