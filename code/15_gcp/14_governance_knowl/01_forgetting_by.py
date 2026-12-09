# Governance: Knowledge Catalog (formerly Dataplex): Forgetting by deleting a key

import hashlib, hmac

keys = {"person-1": b"k1", "person-2": b"k2"}

def token(person):
    return hmac.new(keys[person], person.encode(), hashlib.sha256).hexdigest()[:8]

stored = token("person-1")
del keys["person-1"]
print("person-1" in keys, len(stored), token("person-2") != stored)

# Output: False 8 True. The stored token can no longer be recomputed from the person without the key. Real encryption and legal advice are needed in practice.
