# Kafka Architecture: Brokers, Topics, Partitions: Python: estimate partition count

import math

target, producer, consumer = 120, 20, 10
print(max(math.ceil(target / producer), math.ceil(target / consumer)))

# Output: 12 as a starting estimate, before growth, skew and broker limits
