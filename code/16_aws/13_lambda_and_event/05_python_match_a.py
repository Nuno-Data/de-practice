# Lambda and EventBridge: Python: match an event pattern (simplified)

event = {"source": "shop", "detail-type": "order_created"}
pattern = {"source": ["shop"], "detail-type": ["order_created", "order_changed"]}
print(all(event[key] in values for key, values in pattern.items()))

# Output: True
