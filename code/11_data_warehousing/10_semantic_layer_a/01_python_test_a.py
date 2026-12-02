# Semantic Layer and Metrics: Python: test a metric against its contract

metric = {"name": "net_revenue", "grain": "order", "owner": "finance", "unit": "EUR", "filter": "paid"}
required = {"name", "grain", "owner", "unit", "filter"}
print(required <= metric.keys())

# Output: True
