# Source Systems and Data Contracts: Python: classify a schema change

def change_type(old, new):
    removed = old.keys() - new.keys()
    changed = {name for name in old.keys() & new.keys() if old[name]["type"] != new[name]["type"]}
    required = {name for name in new.keys() - old.keys() if new[name]["required"]}
    return "breaking" if removed or changed or required else "compatible"

old = {"id": {"type": "int", "required": True}}
print(change_type(old, old | {"city": {"type": "str", "required": False}}))
print(change_type(old, old | {"email": {"type": "str", "required": True}}))

# Output: compatible, then breaking. Real rules depend on readers and writers.
