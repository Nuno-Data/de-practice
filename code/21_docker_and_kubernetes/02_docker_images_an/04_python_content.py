# Docker Images and Layers: Python: content addressing

import hashlib

layer = b"pandas==2.3.3\nduckdb==1.4.1\n"
print(hashlib.sha256(layer).hexdigest()[:12], hashlib.sha256(layer).hexdigest() == hashlib.sha256(bytes(layer)).hexdigest())

# Output: a 12-character prefix and True. The same content always gives the same digest, so layers are shared.
