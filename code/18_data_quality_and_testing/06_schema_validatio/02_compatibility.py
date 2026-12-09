# Schema Validation and Data Contracts: Compatibility check of a new version

def compatible(old, new):
    problems = [f"removed {f}" for f in old if f not in new]
    problems += [f"type {f}" for f in old if f in new and old[f]["type"] != new[f]["type"]]
    problems += [f"now required {f}" for f in new if new[f].get("required") and not old.get(f, {}).get("required")]
    return problems or ["compatible"]

v1 = {"id": {"type": "int", "required": True}, "email": {"type": "str"}}
v2 = {"id": {"type": "int", "required": True}, "email": {"type": "str", "required": True}, "phone": {"type": "str"}}
print(compatible(v1, v2))

# Output: ['now required email']. Adding optional phone is fine, making email required breaks old data.
