# Auto Loader: Python: rescue unexpected fields (simulation)

expected = {"id", "total"}
event = {"id": 1, "total": 20, "coupon": "NEW"}
known = {key: value for key, value in event.items() if key in expected}
rescued = {key: value for key, value in event.items() if key not in expected}
print(known, rescued)

# Output: {'id': 1, 'total': 20} {'coupon': 'NEW'}
