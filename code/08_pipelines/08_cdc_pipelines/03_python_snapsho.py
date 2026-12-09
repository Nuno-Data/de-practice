# CDC Pipelines: Python: snapshot plus later changes

snapshot_position = 10
target = {1: "Porto", 2: "Faro"}
changes = [(9, 1, "Old"), (11, 1, "Lisbon"), (12, 3, "Braga")]
for position, key, value in changes:
    if position > snapshot_position:
        target[key] = value
print(target)

# Output: {1: 'Lisbon', 2: 'Faro', 3: 'Braga'}
