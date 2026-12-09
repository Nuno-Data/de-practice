# Replication and Durability: Python: how many in-sync replicas may disappear?

replication, minimum = 3, 2
print(replication - minimum)

# Output: 1 while acks=all writes remain available, under suitable leadership conditions
