# CAP Theorem and Consistency Models: Python: last write wins can lose intent

updates = [(100, {"cart": ["book"]}), (101, {"cart": ["pen"]})]
print(max(updates, key=lambda update: update[0])[1])

# Output: {'cart': ['pen']}. The book is lost, so a merge rule may be better.
