# Secrets Management: Zero-downtime rotation with two versions

valid = {"v1"}
clients = {"job_a": "v1", "job_b": "v1"}
valid.add("v2")
clients = {c: "v2" for c in clients}
ok_during = all(v in valid for v in clients.values())
valid.discard("v1")
print(ok_during, all(v in valid for v in clients.values()), sorted(valid))

# Output: True True ['v2']. Clients move to v2 while both are valid, then v1 is revoked.
