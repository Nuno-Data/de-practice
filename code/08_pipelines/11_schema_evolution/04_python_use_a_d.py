# Schema Evolution: Python: use a default for an optional field

old_event = {"id": 1}
print({"channel": "unknown", **old_event})

# Output: {'channel': 'unknown', 'id': 1}
