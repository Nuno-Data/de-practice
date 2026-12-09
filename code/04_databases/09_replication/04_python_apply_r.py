# Replication: Python: apply replicated events once and in order

events = [(1, "Porto"), (2, "Lisbon"), (2, "Lisbon"), (3, "Faro")]
state, last_version = None, 0
for version, value in events:
    if version <= last_version:
        continue
    if version != last_version + 1:
        raise RuntimeError("missing event")
    state, last_version = value, version
print(state, last_version)

# Output: Faro 3
