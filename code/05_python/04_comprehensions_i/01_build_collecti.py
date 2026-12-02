# Comprehensions, Iterators and Generators: Build collections

rows = [{"id": 1, "total": 20}, {"id": 2, "total": 80}]
print([row["id"] for row in rows if row["total"] > 50])
print({row["id"]: row["total"] for row in rows})

# Output: [2], then {1: 20, 2: 80}
