# Kafka Architecture: Brokers, Topics, Partitions: How many partitions?

import math

def partitions(target_mb, producer_mb, consumer_mb, growth=2):
    return math.ceil(max(target_mb / producer_mb, target_mb / consumer_mb) * growth)

print(partitions(100, 50, 10))

# Output: 20
