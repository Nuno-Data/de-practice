# Working with APIs: Guard the pagination loop

def fetch_all(fetch, max_pages=100):
    rows, cursor, seen = [], None, set()
    for _ in range(max_pages):
        page, cursor = fetch(cursor)
        rows += page
        if cursor is None:
            return rows
        if cursor in seen:
            raise RuntimeError("cursor repeated")
        seen.add(cursor)
    raise RuntimeError("too many pages")

good = {None: ([1], "a"), "a": ([], "b"), "b": ([2], None)}
print(fetch_all(good.get))
bad = {None: ([1], "a"), "a": ([2], "a")}
try:
    fetch_all(bad.get)
except RuntimeError as error:
    print(error)

# Output: [1, 2], even with an empty page in the middle, then cursor repeated
