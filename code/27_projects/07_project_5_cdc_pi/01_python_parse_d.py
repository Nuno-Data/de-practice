# Project 5: CDC Pipeline: Python: parse Debezium-style change events

import json

raw = [
    '{"op": "c", "ts_ms": 1000, "before": null, "after": {"id": 1, "email": "a@example.com", "plan": "basic"}}',
    '{"op": "c", "ts_ms": 1100, "before": null, "after": {"id": 2, "email": "b@example.com", "plan": "pro"}}',
    '{"op": "u", "ts_ms": 1200, "before": {"id": 1, "email": "a@example.com", "plan": "basic"}, "after": {"id": 1, "email": "a@example.com", "plan": "pro"}}',
    '{"op": "d", "ts_ms": 1300, "before": {"id": 2, "email": "b@example.com", "plan": "pro"}, "after": null}'
]
rows = []
for line in raw:
    e = json.loads(line)
    img = e["after"] if e["op"] != "d" else e["before"]
    rows.append((img["id"], e["op"], e["ts_ms"], img["plan"]))
print(rows)

# Output: [(1, 'c', 1000, 'basic'), (2, 'c', 1100, 'pro'), (1, 'u', 1200, 'pro'), (2, 'd', 1300, 'pro')]. For deletes only the before image has the key, so the parser takes it from there.
