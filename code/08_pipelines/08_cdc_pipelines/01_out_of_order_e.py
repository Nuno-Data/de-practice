# CDC Pipelines: Out-of-order events and position checks

def apply(events, check_position):
    target = {}
    for position, key, value in events:
        if check_position and key in target and position <= target[key][0]:
            continue
        target[key] = (position, value)
    return {key: value for key, (position, value) in target.items()}

events = [(1, "c7", "Porto"), (3, "c7", "Lisbon"), (2, "c7", "Faro"), (3, "c7", "Lisbon")]
print(apply(events, False), apply([(1, "c7", "Porto"), (3, "c7", "Lisbon"), (2, "c7", "Faro")], False))
print(apply([(1, "c7", "Porto"), (3, "c7", "Lisbon"), (2, "c7", "Faro")], True))

# Output: {'c7': 'Lisbon'} {'c7': 'Faro'}, then {'c7': 'Lisbon'}. Without a position check, the older value can win.
