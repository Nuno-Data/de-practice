# Glue: Python: bookmark idea

processed, available = {"a.json"}, ["a.json", "b.json", "c.json"]
new = [name for name in available if name not in processed]
print(new)

# Output: ['b.json', 'c.json']
