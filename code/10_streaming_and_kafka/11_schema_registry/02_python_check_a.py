# Schema Registry: Python: check a simplified backward rule

def backward(old, new):
    for name, field in new.items():
        if name not in old and "default" not in field:
            return False
        if name in old and field["type"] != old[name]["type"]:
            return False
    return True

old = {"id": {"type": "int"}}
print(backward(old, old | {"city": {"type": "string", "default": "unknown"}}))
print(backward(old, old | {"email": {"type": "string"}}))

# Output: True, then False. Real Avro resolution has more rules.
