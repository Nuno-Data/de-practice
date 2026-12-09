# Cloud Run and Cloud Run functions: Python: idempotent event handler

processed = set()

def handle(event):
    if event["id"] in processed:
        return "duplicate"
    processed.add(event["id"])
    return "processed"

print(handle({"id": "e1"}), handle({"id": "e1"}))

# Output: processed duplicate. Production state must be durable.
