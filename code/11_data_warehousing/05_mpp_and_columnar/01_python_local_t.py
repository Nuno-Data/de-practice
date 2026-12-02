# MPP and Columnar Execution: Python: local then global aggregation

nodes = [[("Porto", 10), ("Porto", 20)], [("Porto", 5), ("Lisbon", 7)]]
local = []
for rows in nodes:
    totals = {}
    for city, amount in rows:
        totals[city] = totals.get(city, 0) + amount
    local.append(totals)
final = {}
for totals in local:
    for city, amount in totals.items():
        final[city] = final.get(city, 0) + amount
print(sum(len(rows) for rows in nodes), sum(len(x) for x in local), final)

# Output: 4 rows become 3 moved totals, then Porto 35 and Lisbon 7.
