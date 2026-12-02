# Replication and Durability: Python: identify risky partitions

partitions = [
    {"id": 0, "replicas": 3, "isr": 3, "minimum": 2},
    {"id": 1, "replicas": 3, "isr": 2, "minimum": 2},
    {"id": 2, "replicas": 3, "isr": 1, "minimum": 2},
]
print([p["id"] for p in partitions if p["isr"] < p["replicas"]])
print([p["id"] for p in partitions if p["isr"] < p["minimum"]])

# Output: [1, 2] are under-replicated, and [2] cannot accept acks=all writes.
