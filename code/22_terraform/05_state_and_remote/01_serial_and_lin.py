# State and Remote Backends: Serial and lineage protect state

remote = {"lineage": "7f3a", "serial": 42}

def can_push(local):
    if local["lineage"] != remote["lineage"]:
        return "refused: different lineage"
    if local["serial"] <= remote["serial"]:
        return "refused: older or equal serial"
    return "ok"

print(can_push({"lineage": "7f3a", "serial": 40}), "|", can_push({"lineage": "9b1c", "serial": 50}), "|", can_push({"lineage": "7f3a", "serial": 43}))

# Output: refused: older or equal serial | refused: different lineage | ok. Terraform refuses to overwrite newer state or state from another history.
