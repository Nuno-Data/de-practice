# Streaming Fundamentals: Python: an append-only event log

log = []
for event in [{"id": "e1", "amount": 20}, {"id": "e2", "amount": 30}]:
    log.append(event)

def read(offset):
    return log[offset:]

print(sum(event["amount"] for event in read(0)))
print([event["id"] for event in read(1)])

# Output: 50, then ['e2']. Two readers can use different positions.
