# Cosmos DB: Python: hot partition

provisioned, partitions = 30000, 3
per_partition = provisioned / partitions
demand_on_one = 16000
print(per_partition, demand_on_one > per_partition)

# Output: 10000.0 True. One partition is throttled while the container still has free units.
