# Cloud Warehouses: Separating Storage and Compute: Python: isolate workloads

jobs = [("etl", 8), ("bi", 3), ("etl", 6), ("bi", 2)]
pools = {}
for workload, units in jobs:
    pools[workload] = pools.get(workload, 0) + units
print(pools)

# Output: {'etl': 14, 'bi': 5}
