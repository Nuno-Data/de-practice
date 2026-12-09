# Choosing a Tool: Airflow, Dagster, Prefect, Cloud-Native: Total cost, not price

def yearly(service, engineer_share, engineer_cost=70_000):
    return service * 12 + engineer_share * engineer_cost

print(yearly(800, 0.1), yearly(250, 0.5))

# Output: 16600.0 38000.0. With these illustrative numbers the managed service, which looks three times more expensive, costs less than half in total.
