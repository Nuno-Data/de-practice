# Compute: Clusters, Pools, Serverless: Python: estimate illustrative cost

workers, hours, instance_rate, platform_units, unit_rate = 4, 2, 0.5, 2, 0.3
cost = (workers + 1) * hours * instance_rate + (workers + 1) * hours * platform_units * unit_rate
print(round(cost, 2))

# Output: 11.0 with invented rates, not a price quote
