# ConfigMaps, Secrets and Storage: Python: base64 is not encryption

import base64

stored = base64.b64encode(b"s3cr3t-demo").decode()
print(stored, base64.b64decode(stored).decode())

# Output: czNjcjN0LWRlbW8= s3cr3t-demo. Anyone who can read the Secret object can decode it.
