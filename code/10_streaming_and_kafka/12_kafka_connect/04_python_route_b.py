# Kafka Connect: Python: route bad records

good, dead = [], []
for record in [{"id": 1}, {"name": "missing id"}]:
    (good if isinstance(record.get("id"), int) else dead).append(record)
print(len(good), len(dead))

# Output: 1 1
