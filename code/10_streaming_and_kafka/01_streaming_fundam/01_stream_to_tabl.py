# Streaming Fundamentals: Stream to table, with a repeated and a late event

def table(events):
    state = {}
    for key, version, value in events:
        if version > state.get(key, (0, None))[0]:
            state[key] = (version, value)
    return {k: v for k, (_, v) in state.items()}

events = [("a", 1, 10), ("b", 1, 5), ("a", 2, 12)]
print(table(events) == table(events + events[:1]) == table(events[::-1]), table(events))

# Output: True {'a': 12, 'b': 5}
