# Object Storage Basics: Python: verify content

import hashlib

sent = b"order data"
expected = hashlib.sha256(sent).hexdigest()
received = b"order data"
print(hashlib.sha256(received).hexdigest() == expected)

# Output: True
