# Object Storage Basics: Create only if absent

store = {}

def put_if_absent(key, value):
    if key in store:
        return False
    store[key] = value
    return True

print(put_if_absent("log/0007.json", "writer A"), put_if_absent("log/0007.json", "writer B"), store["log/0007.json"])

# Output: True False writer A. The loser must read the new state and retry.
