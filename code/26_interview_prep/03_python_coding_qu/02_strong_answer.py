# Python Coding Questions: Strong answer: Recursion over dictionaries; decide how to handle lists (here: index in the key).

def flatten(obj, prefix=""):
    out = {}
    items = obj.items() if isinstance(obj, dict) else enumerate(obj)
    for k, v in items:
        key = f"{prefix}.{k}" if prefix else str(k)
        if isinstance(v, (dict, list)) and v:
            out.update(flatten(v, key))
        else:
            out[key] = v
    return out

print(flatten({"id": 7, "user": {"name": "Ana", "tags": ["a", "b"]}, "meta": {}}))

# Output: {'id': 7, 'user.name': 'Ana', 'user.tags.0': 'a', 'user.tags.1': 'b', 'meta': {}}. Empty containers are kept as values so no field disappears.
