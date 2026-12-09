# Schema Evolution: Python: read two versions

def read(event):
    if event["version"] == 1:
        return {"id": event["id"], "display_name": event["name"]}
    if event["version"] == 2:
        return {"id": event["id"], "display_name": event["display_name"]}
    raise ValueError("unsupported version")

print(read({"version": 1, "id": 1, "name": "Ana"}))
print(read({"version": 2, "id": 1, "display_name": "Ana"}))

# Output: the same internal record for both versions
