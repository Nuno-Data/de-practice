# Design: Real-Time Event Pipeline: Python: deduplication by event ID

seen, out = set(), []
for event_id, value in [("e1", 5), ("e2", 3), ("e1", 5), ("e3", 7)]:
    if event_id not in seen:
        seen.add(event_id)
        out.append(value)
print(sum(out))

# Output: 15. The retried event e1 is counted once. In production the seen set lives in state with a time limit.
