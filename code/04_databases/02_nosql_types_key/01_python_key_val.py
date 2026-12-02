# NoSQL Types: Key-Value, Document, Column-Family, Graph: Python: key-value lookup by a composite key

items = {
    ("CUSTOMER#7", "ORDER#2026-01-01#10"): {"total": 50},
    ("CUSTOMER#7", "ORDER#2026-02-01#11"): {"total": 30},
    ("CUSTOMER#8", "ORDER#2026-01-03#12"): {"total": 20},
}
result = [v for (pk, sk), v in items.items()
          if pk == "CUSTOMER#7" and sk.startswith("ORDER#2026-01")]
print(result)

# Output: [{'total': 50}]. A real database uses its key structure rather than scanning a dictionary.
