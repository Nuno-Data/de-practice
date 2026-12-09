# Artifacts, Versioning and Releases: Python: content digest identifies an artifact

import hashlib

build = b"wheel contents v1.4.3"
print("sha256:" + hashlib.sha256(build).hexdigest()[:16])

# Output: a digest that changes if one byte changes. Deploy by digest, not by a moving tag like latest.
