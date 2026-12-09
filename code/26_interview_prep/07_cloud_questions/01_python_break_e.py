# Cloud Questions: Python: break-even between serverless and a cluster

cluster_per_hour = 12.0
serverless_per_busy_hour = 20.0
for busy_hours in (4, 14, 20):
    print(busy_hours, round(24 * cluster_per_hour), round(busy_hours * serverless_per_busy_hour))

# Output: 4 288 80 / 14 288 280 / 20 288 400. With these illustrative prices, serverless is cheaper until about 14 busy hours a day.
