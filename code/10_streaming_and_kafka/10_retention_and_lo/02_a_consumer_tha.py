# Retention and Log Compaction: A consumer that missed the tombstone

def rebuild(log, state=None):
    state = dict(state or {})
    for key, value in log:
        if value is None:
            state.pop(key, None)
        else:
            state[key] = value
    return state

before = rebuild([("a", 1), ("b", 2)])
compacted = [("b", 2), ("c", 3)]
print(rebuild(compacted, before), rebuild(compacted))

# Output: {'a': 1, 'b': 2, 'c': 3} {'b': 2, 'c': 3}. The tombstone for a was already removed, so the old state keeps it.
