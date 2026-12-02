# Data Vault: Python: create a hash difference

import hashlib, json

def hash_diff(record):
    text = json.dumps(record, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()

old = {"city": "Porto", "segment": "retail"}
same = {"segment": "retail", "city": "Porto"}
new = {"city": "Lisbon", "segment": "retail"}
print(hash_diff(old) == hash_diff(same), hash_diff(old) == hash_diff(new))

# Output: True False
