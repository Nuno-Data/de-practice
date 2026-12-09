# Retention and Deletion: Python: crypto-shredding

keys = {"user-7": b"k7", "user-8": b"k8"}
store = {"user-7": "encrypted-blob-7", "user-8": "encrypted-blob-8"}
del keys["user-7"]
print([u for u in store if u in keys])

# Output: ['user-8']. User 7's data remains stored but can no longer be decrypted.
