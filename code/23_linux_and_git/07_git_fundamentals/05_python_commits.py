# Git Fundamentals: Python: commits are content hashes

import hashlib

def blob_id(content: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(content) + content).hexdigest()

print(blob_id(b"select 1\n")[:12])

# Output: 82198eaf87be, the same ID that git hash-object prints for a file containing select 1. Git stores files by the hash of their content.
