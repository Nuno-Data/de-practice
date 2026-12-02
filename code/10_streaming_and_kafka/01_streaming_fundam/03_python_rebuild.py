# Streaming Fundamentals: Python: rebuild state by replay

events = [("added", 2), ("removed", 1), ("added", 4)]
stock = sum(quantity if kind == "added" else -quantity for kind, quantity in events)
print(stock)

# Output: 5
