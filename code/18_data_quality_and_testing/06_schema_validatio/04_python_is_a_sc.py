# Schema Validation and Data Contracts: Python: is a schema change breaking

old = {"order_id": "int", "amount": "float", "note": "str"}
new = {"order_id": "int", "amount": "str", "channel": "str"}
removed = sorted(old.keys() - new.keys())
changed = sorted(k for k in old.keys() & new.keys() if old[k] != new[k])
added = sorted(new.keys() - old.keys())
print(removed, changed, added, "breaking" if removed or changed else "safe")

# Output: ['note'] ['amount'] ['channel'] breaking
