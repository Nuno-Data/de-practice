# Retention and Log Compaction: Python: rebuild live state

state = {}
for key, value in [("A", 10), ("B", 20), ("A", 30), ("B", None)]:
    if value is None:
        state.pop(key, None)
    else:
        state[key] = value
print(state)

# Output: {'A': 30}
