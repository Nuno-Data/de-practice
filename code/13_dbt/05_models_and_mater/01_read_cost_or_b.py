# Models and Materializations: Read cost or build cost

def daily(reads, build, read_view, read_table):
    return {"view": reads * read_view, "table": build + reads * read_table}

for reads in (2, 500):
    cost = daily(reads, 1, 1, 0.01)
    print(reads, cost, min(cost, key=cost.get))

# Output: 2 {'view': 2, 'table': 1.02} table, then 500 {'view': 500, 'table': 6.0} table. Storage and refresh work can reverse the first, small difference.
