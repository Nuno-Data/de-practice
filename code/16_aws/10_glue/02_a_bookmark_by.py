# Glue: A bookmark by time misses a late file

files = [("a", 10), ("b", 20), ("late", 15)]
bookmark = 20
missed = [f for f, t in files if t <= bookmark and f not in {"a", "b"}]
done = {"a", "b"}
by_name = [f for f, _ in files if f not in done]
print(missed, by_name)

# Output: ['late'] ['late']. A pure time rule would skip it, and a list of processed names finds it. Real bookmarks have more rules, so test yours.
