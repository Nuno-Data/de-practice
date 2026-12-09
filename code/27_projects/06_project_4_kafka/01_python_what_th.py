# Project 4: Kafka Streaming Pipeline: Python: what the stream processor must do (simulation)

import zlib

events = [("o1", "PT", 60, 10.0), ("o2", "DE", 75, 5.0), ("o1", "PT", 60, 10.0), ("o3", "PT", 130, 7.0), ("o4", "DE", 110, 3.0), ("o5", "PT", 300, 4.0), ("o6", "DE", 40, 9.0)]
partitions = 3
by_partition = {}
for oid, *_ in events:
    by_partition.setdefault(zlib.crc32(oid.encode()) % partitions, []).append(oid)
seen, windows, late, max_ts, delay = set(), {}, [], 0, 120
for oid, country, ts, amount in events:
    if oid in seen:
        continue
    seen.add(oid)
    max_ts = max(max_ts, ts)
    start = ts // 60 * 60
    if start + 60 <= max_ts - delay:
        late.append(oid)
        continue
    windows[(start, country)] = windows.get((start, country), 0) + amount
print(sorted(windows.items()), late, len(by_partition))

# Output: [((60, 'DE'), 8.0), ((60, 'PT'), 10.0), ((120, 'PT'), 7.0), ((300, 'PT'), 4.0)] ['o6'] 2. The duplicate o1 is counted once; o4 arrives late but inside the 2-minute watermark and is added to its window; o6 arrives after the watermark passed its window and is set aside. With only six keys, the stable hash happens to use 2 of the 3 partitions; each order always maps to the same partition, so its events stay in order.
