# Change Data Capture: Python: apply events idempotently

events = [
    (1, "I", 1, "Porto"), (2, "U", 1, "Lisbon"),
    (2, "U", 1, "Lisbon"), (3, "I", 2, "Faro"), (4, "D", 1, None),
]
target, last_position = {}, 0
for position, operation, key, value in events:
    if position <= last_position:
        continue
    if operation == "D":
        target.pop(key, None)
    else:
        target[key] = value
    last_position = position
print(target, last_position)

# Output: {2: 'Faro'} 4. Store the target change and position atomically in production.
