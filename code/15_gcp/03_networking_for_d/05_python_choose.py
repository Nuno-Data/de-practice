# Networking for Data Engineers: Python: choose allowed traffic (simulation)

rules = [{"source": "10.0.1.0/24", "port": 5432, "allow": True}]

def allowed(source, port):
    return any(rule["source"] == source and rule["port"] == port and rule["allow"] for rule in rules)

print(allowed("10.0.1.0/24", 5432), allowed("0.0.0.0/0", 5432))

# Output: True False
