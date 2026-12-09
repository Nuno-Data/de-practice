# Working with APIs: Follow cursor pages

pages = {None: ([1, 2], "a"), "a": ([3], None)}

def fetch(cursor):
    return pages[cursor]

def items():
    cursor = None
    while True:
        rows, cursor = fetch(cursor)
        yield from rows
        if cursor is None:
            break

print(list(items()))

# Output: [1, 2, 3]
