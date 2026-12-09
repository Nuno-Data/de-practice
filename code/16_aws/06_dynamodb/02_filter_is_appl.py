# DynamoDB: Filter is applied after reading

items = [{"status": "open" if i % 50 == 0 else "done", "kb": 2} for i in range(1000)]
read_units = sum(i["kb"] for i in items) / 8
returned = sum(1 for i in items if i["status"] == "open")
sparse_units = returned * 2 / 8
print(read_units, returned, sparse_units)

# Output: 250.0 20 5.0. Reading all to return 20 items costs 250 units, and a sparse index about 5 in this simplified model.
