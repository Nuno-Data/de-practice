# Producers: Python: reject stale retry sequences (simplified)

accepted, last = [], -1
for sequence, value in [(0, "a"), (1, "b"), (1, "b"), (2, "c")]:
    if sequence == last + 1:
        accepted.append(value)
        last = sequence
print(accepted)

# Output: ['a', 'b', 'c']
