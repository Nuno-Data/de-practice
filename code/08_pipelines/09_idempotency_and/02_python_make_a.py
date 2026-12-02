# Idempotency and Reprocessing: Python: make a run key

import hashlib, json

def run_key(pipeline, start, end, version):
    text = json.dumps([pipeline, start, end, version], separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()[:12]

print(run_key("orders", "2026-01-01", "2026-01-02", "v1") == run_key("orders", "2026-01-01", "2026-01-02", "v1"))
print(run_key("orders", "2026-01-01", "2026-01-02", "v1") == run_key("orders", "2026-01-01", "2026-01-02", "v2"))

# Output: True, then False
