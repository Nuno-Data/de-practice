# What Orchestration Solves: Python: stop downstream work after failure

tasks = {"extract": [], "transform": ["extract"], "publish": ["transform"], "audit": []}
outcomes = {"extract": True, "transform": False, "audit": True}
states = {}
for name, upstream in tasks.items():
    if any(states[parent] != "success" for parent in upstream):
        states[name] = "upstream_failed"
    else:
        states[name] = "success" if outcomes[name] else "failed"
print(states)

# Output: transform failed, publish is upstream_failed, and audit succeeds.
