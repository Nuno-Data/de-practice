# XComs, Variables and Parameters: Python: pass a reference, not the dataset

message = {"uri": "s3://my-bucket/orders/run=r1", "rows": 1_000_000, "checksum": "abc123"}
print(len(str(message)) < 500, message["uri"])

# Output: True and the object URI
