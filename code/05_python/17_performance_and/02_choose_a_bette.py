# Performance and Memory Profiling: Choose a better algorithm

orders = [{"customer_id": n} for n in [1, 2, 99]]
customers = [{"id": n} for n in range(50)]
customer_ids = {customer["id"] for customer in customers}
print(sum(order["customer_id"] in customer_ids for order in orders))

# Output: 2. The set avoids scanning all customers for each order.
