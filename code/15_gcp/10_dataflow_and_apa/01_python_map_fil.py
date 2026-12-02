# Dataflow and Apache Beam: Python: map, filter and group idea

events = [("Porto", 20), ("Porto", 30), ("Lisbon", -1)]
totals = {}
for city, amount in events:
    if amount >= 0:
        totals[city] = totals.get(city, 0) + amount
print(totals)

# Output: {'Porto': 50}
