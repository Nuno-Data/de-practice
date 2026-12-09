# Lambda and EventBridge: Python: idempotent Lambda-style handler

seen = set()

def handler(event, context=None):
    processed = 0
    for record in event["Records"]:
        if record["messageId"] not in seen:
            seen.add(record["messageId"])
            processed += 1
    return processed

event = {"Records": [{"messageId": "m1"}, {"messageId": "m1"}, {"messageId": "m2"}]}
print(handler(event))

# Output: 2. Use durable state in production.
