# Change Data Capture: Out-of-order and repeated changes

def apply(target, events):
    for key, pos, op, value in events:
        if pos <= target.get(key, (0, None))[0]:
            continue
        target[key] = (pos, None if op == "d" else value)
    return {k: v for k, (_, v) in target.items() if v is not None}

events = [(1, 10, "c", "Ana"), (2, 11, "c", "Rui"), (1, 12, "u", "Ana M"), (2, 13, "d", None)]
print(apply({}, events))
print(apply({}, events + events[:2]), apply({}, events[::-1]))

# Output: {1: 'Ana M'} in all three cases: normal, replayed and reversed. Keeping the deleted key with its position is what makes it safe.
