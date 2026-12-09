# Lambda and EventBridge: Global state leaks between invocations

seen = []

def handler(event):
    seen.append(event["id"])
    return len(seen)

def fixed(event):
    local = [event["id"]]
    return len(local)

print(handler({"id": 1}), handler({"id": 2}), fixed({"id": 1}), fixed({"id": 2}))

# Output: 1 2 1 1
