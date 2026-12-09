# Bigtable and Firestore: A sharded counter

import random

random.seed(4)
shards = [0] * 10
for _ in range(1000):
    shards[random.randrange(10)] += 1
print(sum(shards), max(shards) < 150)

# Output: 1000 True. Each shard receives about a tenth of the writes, and a read sums ten documents.
