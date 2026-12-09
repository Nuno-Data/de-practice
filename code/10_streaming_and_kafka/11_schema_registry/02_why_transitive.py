# Schema Registry: Why transitive matters

def can_read(reader, writer):
    return all(f in writer or "default" in spec for f, spec in reader.items())

v1 = {"id": {}}
v2 = {"id": {}, "x": {"default": 0}}
v3 = {"id": {}, "x": {}}
print(can_read(v2, v1), can_read(v3, v2), can_read(v3, v1))

# Output: True True False. Each step was compatible, but version 3 cannot read version 1.
