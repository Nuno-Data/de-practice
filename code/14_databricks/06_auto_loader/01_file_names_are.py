# Auto Loader: File names are the memory

processed, rows = set(), []

def load(path, content, allow_overwrites=False, version=1):
    key = (path, version) if allow_overwrites else path
    if key in processed:
        return 0
    processed.add(key)
    rows.extend(content)
    return len(content)

print(load("a.json", [1, 2]), load("a.json", [1, 2, 3]), load("a_copy.json", [1, 2]), len(rows), len(set(rows)))

# Output: 2 0 2 4 2. An overwritten file is ignored, a copy is loaded again.
