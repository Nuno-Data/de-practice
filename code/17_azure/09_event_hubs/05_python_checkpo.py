# Event Hubs: Python: checkpoint and duplicates

events = list(range(1, 8))
processed, checkpoint = [], 0
for e in events[:5]:
    processed.append(e)
    if e % 3 == 0:
        checkpoint = e
for e in [x for x in events if x > checkpoint]:
    processed.append(e)
print(len(processed), len(set(processed)))

# Output: 9 7. Events 4 and 5 are processed twice after the crash.
