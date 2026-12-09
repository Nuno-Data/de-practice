# Continuous Integration: Python: cache key from the lock file

import hashlib

lock = "duckdb==2.0.1\npandas==3.1.2\n"
print("pip-" + hashlib.sha256(lock.encode()).hexdigest()[:12])

# Output: pip-978f4ba0c7cd. The cache is reused until the lock file changes.
