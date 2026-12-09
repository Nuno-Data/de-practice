# DynamoDB: Python: query a key range

items = [
    {"pk": "CUSTOMER#7", "sk": "ORDER#2026-01-01", "total": 50},
    {"pk": "CUSTOMER#7", "sk": "PROFILE", "name": "Ana"},
    {"pk": "CUSTOMER#8", "sk": "ORDER#2026-01-02", "total": 20},
]
print([item["total"] for item in items if item["pk"] == "CUSTOMER#7" and item["sk"].startswith("ORDER#")])

# Output: [50]. A real query uses keys instead of scanning this list.
