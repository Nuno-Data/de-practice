# Declarative Pipelines: Frozen or current join

orders = [("o1", "c1"), ("o2", "c1")]
city = {"c1": "Porto"}
streaming = [(orders[0][0], city["c1"])]
city["c1"] = "Lisbon"
streaming.append((orders[1][0], city["c1"]))
materialized = [(o, city[c]) for o, c in orders]
print(streaming, materialized)

# Output: [('o1', 'Porto'), ('o2', 'Lisbon')] [('o1', 'Lisbon'), ('o2', 'Lisbon')]
