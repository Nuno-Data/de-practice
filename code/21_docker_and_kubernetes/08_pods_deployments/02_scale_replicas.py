# Pods, Deployments and Services: Scale replicas on consumer lag (KEDA idea)

import math

lag, target_per_replica, max_replicas, partitions = 45_000, 5_000, 20, 12
print(min(math.ceil(lag / target_per_replica), max_replicas, partitions))

# Output: 9. Lag needs 9 consumers; more than the partition count (12) would sit idle.
