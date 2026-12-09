# Materialized Views and Caching: When does it pay?

def daily_cost(query_cost, reads, refreshes, read_cost=0.01):
    return query_cost * reads, round(query_cost * refreshes + read_cost * reads, 2)

print(daily_cost(2, 300, 24), daily_cost(2, 5, 24))

# Output: (600, 51.0) (10, 48.05). Materialize the first, not the second.
