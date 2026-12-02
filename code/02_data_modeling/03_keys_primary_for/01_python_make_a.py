# Keys: Primary, Foreign, Natural, Surrogate: Python: make a deterministic key

import hashlib, json

def make_key(*parts):
    text = json.dumps(parts, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()

print(make_key("shop", "7") == make_key("shop", "7"))
print(make_key("ab", "c") == make_key("a", "bc"))

# Output: True, then False
