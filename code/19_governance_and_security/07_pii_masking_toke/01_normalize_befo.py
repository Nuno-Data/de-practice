# PII: Masking, Tokenization, Anonymization: Normalize before keyed hashing

import hmac, hashlib

key = b"from-secret-manager"
token = lambda e: hmac.new(key, e.strip().lower().encode(), hashlib.sha256).hexdigest()[:10]
raw = lambda e: hmac.new(key, e.encode(), hashlib.sha256).hexdigest()[:10]
print(raw("Ana@Example.com ") == raw("ana@example.com"), token("Ana@Example.com ") == token("ana@example.com"))

# Output: False True. Without normalization the same person gets two tokens and joins fail.
