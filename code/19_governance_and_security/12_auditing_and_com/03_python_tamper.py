# Auditing and Compliance: Python: tamper evidence with a hash chain

import hashlib

def chain(entries):
    h, out = "0", []
    for e in entries:
        h = hashlib.sha256((h + e).encode()).hexdigest()[:8]
        out.append(h)
    return out

original = chain(["login ana", "read customers", "logout ana"])
edited = chain(["login ana", "read sales", "logout ana"])
print(original[-1] == edited[-1])

# Output: False. Changing one old entry changes every later hash.
