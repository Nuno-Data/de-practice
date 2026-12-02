# Monitoring, Alerting and SLAs: Python: avoid repeated alerts

states = [("orders", "bad"), ("orders", "bad"), ("orders", "good"), ("orders", "bad")]
previous, alerts = {}, []
for dataset, state in states:
    if state == "bad" and previous.get(dataset) != "bad":
        alerts.append(dataset)
    previous[dataset] = state
print(alerts)

# Output: ['orders', 'orders']. Alerts occur when the state becomes bad.
