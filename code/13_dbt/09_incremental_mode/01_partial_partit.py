# Incremental Models: Partial partition overwrite loses rows

table = {"2026-01-01": [1, 2, 3], "2026-01-02": [4]}
late_only = {"2026-01-01": [9]}
overwritten = {**table, **late_only}
complete = {**table, "2026-01-01": [1, 2, 3, 9]}
print(overwritten["2026-01-01"], complete["2026-01-01"])

# Output: [9] [1, 2, 3, 9]
