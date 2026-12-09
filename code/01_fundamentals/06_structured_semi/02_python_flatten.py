# Structured, Semi-Structured and Unstructured Data: Python: flatten nested JSON

import json

text = '{"order_id": 1042, "customer": {"id": 7}, "items": [{"sku": "A1", "qty": 2}, {"sku": "B2", "qty": 1}]}'
order = json.loads(text)
rows = [
    (order["order_id"], order["customer"]["id"], item["sku"], item["qty"])
    for item in order["items"]
]
print(rows)

# Output: [(1042, 7, 'A1', 2), (1042, 7, 'B2', 1)]
