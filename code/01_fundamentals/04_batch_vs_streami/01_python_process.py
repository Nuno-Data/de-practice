# Batch vs Streaming: Python: process a stream with deduplication

def event_stream():
    yield {"id": "a", "amount": 10}
    yield {"id": "b", "amount": 20}
    yield {"id": "a", "amount": 10}

seen, running_total = set(), 0
for event in event_stream():
    if event["id"] in seen:
        continue
    seen.add(event["id"])
    running_total += event["amount"]
    print(event["id"], running_total)

# Output: a 10, then b 30. The repeated event is ignored.
