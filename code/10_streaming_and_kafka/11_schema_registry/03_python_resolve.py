# Schema Registry: Python: resolve an old record with a default

fields = {"id": None, "city": "unknown"}

def read(record):
    missing = [name for name, default in fields.items() if name not in record and default is None]
    if missing:
        raise ValueError(missing)
    return {name: record.get(name, default) for name, default in fields.items()}

print(read({"id": 1}))

# Output: {'id': 1, 'city': 'unknown'}
