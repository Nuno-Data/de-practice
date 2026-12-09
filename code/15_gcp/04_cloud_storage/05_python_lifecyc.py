# Cloud Storage: Python: lifecycle policy as data

policy = {"rule": [{"action": {"type": "SetStorageClass", "storageClass": "NEARLINE"}, "condition": {"age": 30}}]}
print(policy["rule"][0]["condition"]["age"])

# Output: 30
