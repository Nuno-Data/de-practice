# Infrastructure as Code Basics: Python: idempotency

def apply(desired, actual):
    return set(desired), len(set(desired) ^ set(actual))

state, changes1 = apply({"a", "b"}, {"a"})
state, changes2 = apply({"a", "b"}, state)
print(changes1, changes2)

# Output: 1 0. The second apply finds nothing to change.
