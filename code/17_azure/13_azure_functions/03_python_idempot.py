# Azure Functions and Logic Apps: Python: idempotent handler

done, loaded = set(), []

def handle(event):
    key = (event["blob"], event["etag"])
    if key in done:
        return "skipped"
    loaded.append(event["blob"])
    done.add(key)
    return "loaded"

e = {"blob": "orders.csv", "etag": "0x1"}
print(handle(e), handle(e), handle({"blob": "orders.csv", "etag": "0x2"}))

# Output: loaded skipped loaded
