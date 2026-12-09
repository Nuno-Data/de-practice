# Cloud Storage: Python: generation precondition (simulation)

objects = {"report.json": {"generation": 5, "value": "old"}}

def write(name, value, expected):
    current = objects.get(name, {"generation": 0})
    if current["generation"] != expected:
        return 412
    objects[name] = {"generation": expected + 1, "value": value}
    return 200

print(write("report.json", "new", 5), write("report.json", "stale", 5))

# Output: 200 412
