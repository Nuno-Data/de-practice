# Functions, Arguments and Scope: Avoid a mutable default

def add_bad(value, items=[]):
    items.append(value)
    return items

def add_good(value, items=None):
    items = [] if items is None else items
    items.append(value)
    return items

print(add_bad(1), add_bad(2))
print(add_good(1), add_good(2))

# Output: [1, 2] [1, 2], then [1] [2]
