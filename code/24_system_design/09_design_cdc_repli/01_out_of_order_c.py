# Design: CDC Replication Platform: Out-of-order changes are resolved by sequence

changes = [(7, "u", 205, "address B"), (7, "u", 201, "address A"), (9, "d", 204, None)]
state = {7: "address 0", 9: "x"}
latest = {}
for key, op, lsn, value in changes:
    if key not in latest or lsn > latest[key][0]:
        latest[key] = (lsn, op, value)
for key, (lsn, op, value) in latest.items():
    if op == "d":
        state.pop(key, None)
    else:
        state[key] = value
print(state)

# Output: {7: 'address B'}. The change with sequence 201 arrived after 205 but is older, so address B correctly wins; key 9 is deleted.
