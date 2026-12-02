# Auto Loader: Python: discover each file version once (simulation)

checkpoint = {("orders-1.json", "v1")}
available = [("orders-1.json", "v1"), ("orders-2.json", "v1"), ("orders-1.json", "v2")]
new = [item for item in available if item not in checkpoint]
print(new)

# Output: orders-2 version 1 and orders-1 version 2. Replaced files need an explicit source policy.
