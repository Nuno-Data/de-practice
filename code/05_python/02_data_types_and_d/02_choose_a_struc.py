# Data Types and Data Structures: Choose a structure

orders = [{"id": 1, "city": "Porto"}, {"id": 2, "city": "Lisbon"}]
by_id = {order["id"]: order for order in orders}
cities = {order["city"] for order in orders}
print(by_id[2]["city"], sorted(cities))

# Output: Lisbon ['Lisbon', 'Porto']
