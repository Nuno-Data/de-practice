# Sensors and Event-Driven Triggers: Python: ignore a duplicate event

seen, started = set(), []
for event in [{"id": "e1"}, {"id": "e1"}, {"id": "e2"}]:
    if event["id"] not in seen:
        seen.add(event["id"])
        started.append(event["id"])
print(started)

# Output: ['e1', 'e2']. Use durable state in production.
