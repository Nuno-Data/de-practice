# Event Hubs: Python: throughput units

from math import ceil

events, kb = 6000, 0.5
print(max(ceil(events / 1000), ceil(events * kb / 1024)))

# Output: 6. The number of events is the limit here, not the bytes.
