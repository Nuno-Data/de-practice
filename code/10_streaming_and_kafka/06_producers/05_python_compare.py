# Producers: Python: compare compressed batches

import gzip, json

messages = [json.dumps({"city": "Porto", "status": "paid"}).encode() for _ in range(100)]
separate = sum(len(gzip.compress(message)) for message in messages)
together = len(gzip.compress(b"\n".join(messages)))
print(together < separate)

# Output: True
