# Cosmos DB: Average use hides a hot partition

partitions, limit = 5, 10_000
load = [2000, 1500, 14000, 1800, 1700]
print(round(sum(load) / (partitions * limit) * 100), [round(x / limit * 100) for x in load])

# Output: 42 [20, 15, 140, 18, 17]. The average is 42 percent, but one partition is over its limit.
