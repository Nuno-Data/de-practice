# Consumers and Consumer Groups: Python: calculate useful parallelism

partitions, consumers = 6, 10
print(min(partitions, consumers), max(0, consumers - partitions))

# Output: 6 active and 4 idle consumers in a classic group
