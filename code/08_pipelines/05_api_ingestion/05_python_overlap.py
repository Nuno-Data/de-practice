# API Ingestion: Python: overlap and deduplicate

received = [{"id": 1, "version": 1}, {"id": 1, "version": 2}, {"id": 2, "version": 1}]
latest = {}
for row in received:
    if row["id"] not in latest or row["version"] > latest[row["id"]]["version"]:
        latest[row["id"]] = row
print(sorted((row["id"], row["version"]) for row in latest.values()))

# Output: [(1, 2), (2, 1)]
