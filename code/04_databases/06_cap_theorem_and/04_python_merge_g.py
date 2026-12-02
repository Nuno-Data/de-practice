# CAP Theorem and Consistency Models: Python: merge grow-only counters

replica_a = {"a": 3, "b": 1}
replica_b = {"a": 2, "b": 4}
merged = {node: max(replica_a[node], replica_b[node]) for node in replica_a}
print(sum(merged.values()))

# Output: 7
