# Lambda and EventBridge: Python: report partial batch failures

def handler(event, context=None):
    failures = []
    for record in event["Records"]:
        try:
            int(record["body"])
        except ValueError:
            failures.append({"itemIdentifier": record["messageId"]})
    return {"batchItemFailures": failures}

print(handler({"Records": [{"messageId": "a", "body": "1"}, {"messageId": "b", "body": "bad"}]}))

# Output: message b is returned as failed.
