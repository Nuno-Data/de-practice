# CAP Theorem and Consistency Models: Last write wins loses an item, a merge does not

porto = {"items": {"book", "pen"}, "time": 10}
lisbon = {"items": {"book", "lamp"}, "time": 11}
print(sorted(max(porto, lisbon, key=lambda c: c["time"])["items"]))
print(sorted(porto["items"] | lisbon["items"]))

# Output: ['book', 'lamp'], then ['book', 'lamp', 'pen']. A union cannot represent removals, so a real cart needs more.
