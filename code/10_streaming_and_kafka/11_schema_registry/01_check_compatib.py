# Schema Registry: Check compatibility like a registry

def can_read(reader, writer):
    return all(f in writer or "default" in spec for f, spec in reader.items())

v1 = {"id": {}, "city": {}}
added_default = {**v1, "tier": {"default": "none"}}
added_required = {**v1, "tier": {}}
removed = {"id": {}}
renamed = {"id": {}, "town": {}}
for name, new in [("add default", added_default), ("add required", added_required), ("remove", removed), ("rename", renamed)]:
    print(name, "backward", can_read(new, v1), "forward", can_read(v1, new))

# Output: add default True True, add required False True, remove True False, rename False False
