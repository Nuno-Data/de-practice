# Schema Registry: Python: schema ID envelope (demonstration)

import json, struct

payload = struct.pack(">bI", 0, 42) + json.dumps({"id": 1}).encode()
magic, schema_id = struct.unpack(">bI", payload[:5])
print(magic, schema_id, json.loads(payload[5:]))

# Output: 0 42 {'id': 1}. Use the registry's serializer for real messages.
