# Pub/Sub: Python: idempotent handler

seen, total = set(), 0
for event_id, amount in [("e1", 20), ("e1", 20), ("e2", 30)]:
    if event_id not in seen:
        seen.add(event_id)
        total += amount
print(total)

# Output: 50. Use durable state in production.
