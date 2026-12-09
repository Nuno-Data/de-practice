# Installation and Core Workflow: Failure halfway: no automatic rollback

steps = ["create network", "create subnet", "create database", "create user"]
applied = []
for s in steps:
    if s == "create database":
        print("error:", s, "| applied and kept in state:", applied)
        break
    applied.append(s)

# Output: error: create database | applied and kept in state: ['create network', 'create subnet']. A rerun continues from there; nothing is undone automatically.
