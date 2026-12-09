# Structured, Semi-Structured and Unstructured Data: Detect a renamed field by its null rate

import json

lines = ['{"id": 1, "city": "Porto"}', '{"id": 2, "town": "Faro"}', '{"id": 3, "town": "Lisbon"}']
rows = [json.loads(line) for line in lines]
fields = sorted({k for r in rows for k in r})
print({f: round(sum(f not in r for r in rows) / len(rows), 2) for f in fields})

# Output: {'city': 0.67, 'id': 0.0, 'town': 0.33}. The city field is disappearing while town appears.
