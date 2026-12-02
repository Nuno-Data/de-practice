# Consumers and Consumer Groups: Python: assign partitions

partitions, consumers = list(range(5)), ["c1", "c2", "c3"]
assignment = {name: [] for name in consumers}
for index, partition in enumerate(partitions):
    assignment[consumers[index % len(consumers)]].append(partition)
print(assignment)

# Output: {'c1': [0, 3], 'c2': [1, 4], 'c3': [2]}
