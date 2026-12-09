# Apache Hudi: Python: upsert by record key and ordering (simulation)

target = {1: {"id": 1, "city": "Porto", "version": 1}}
changes = [{"id": 1, "city": "Lisbon", "version": 2}, {"id": 1, "city": "Old", "version": 1}, {"id": 2, "city": "Faro", "version": 1}]
for row in changes:
    old = target.get(row["id"])
    if old is None or row["version"] >= old["version"]:
        target[row["id"]] = row
print([(row["id"], row["city"]) for row in target.values()])

# Output: [(1, 'Lisbon'), (2, 'Faro')]
